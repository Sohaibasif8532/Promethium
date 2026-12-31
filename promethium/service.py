"""SQLite deployment registry, durable LangGraph state, idempotent local outbox."""
import hashlib
import json
import sqlite3
import threading
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from .graph import build_graph
from .models import available_models
from .schema import DeploymentSpec

class NotFound(Exception):
    pass

class Conflict(Exception):
    pass

class Service:
    def __init__(self, db_path: str):
        self.db = sqlite3.connect(db_path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS deployments(id TEXT PRIMARY KEY, spec TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, deployment_id TEXT NOT NULL, event_id TEXT NOT NULL,
          event_hash TEXT NOT NULL, UNIQUE(deployment_id, event_id));
        CREATE TABLE IF NOT EXISTS outbox(run_id TEXT PRIMARY KEY, artifact TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS run_errors(run_id TEXT PRIMARY KEY);
        """)
        self.checkpointer = SqliteSaver(self.db)
        self.graph = build_graph(self.checkpointer)

    def close(self):
        with self.lock:
            self.db.close()

    @staticmethod
    def config(run_id):
        return {"configurable": {"thread_id": run_id}, "recursion_limit": 30}

    def deploy(self, config: DeploymentSpec):
        if config.agent.model not in available_models():
            raise ValueError("Live model not enabled/configured")
        deploy_id = uuid.uuid4().hex
        with self.lock, self.db:
            self.db.execute("INSERT INTO deployments VALUES (?, ?)", (deploy_id, config.model_dump_json()))
        return {"id": deploy_id, "deployment": config.model_dump(mode="json")}

    def deployments(self):
        with self.lock:
            return [{"id": r["id"], "deployment": json.loads(r["spec"])}
                    for r in self.db.execute("SELECT id, spec FROM deployments ORDER BY rowid DESC")]

    def run(self, deploy_id, event_id, event):
        event_hash = hashlib.sha256(event.encode()).hexdigest()
        with self.lock:
            d = self.db.execute("SELECT spec FROM deployments WHERE id=?", (deploy_id,)).fetchone()
            if d is None:
                raise NotFound("Deployment not found")
            current = self.db.execute("SELECT id, event_hash FROM runs WHERE deployment_id=? AND event_id=?", (deploy_id, event_id)).fetchone()
            if current:
                if current["event_hash"] != event_hash:
                    raise Conflict("Event ID was already used for different input")
                return self.get(current["id"])
            run_id = uuid.uuid4().hex
            with self.db:
                self.db.execute("INSERT INTO runs VALUES (?, ?, ?, ?)", (run_id, deploy_id, event_id, event_hash))
            try:
                self.graph.invoke({"run_id": run_id, "deployment": json.loads(d["spec"]), "event": event,
                                   "events": [], "status": "running"}, self.config(run_id))
            except Exception:
                # Never expose provider responses, credentials or raw exception details.
                with self.db:
                    self.db.execute("INSERT OR IGNORE INTO run_errors VALUES (?)", (run_id,))
            return self.get(run_id)

    def get(self, run_id):
        with self.lock:
            row = self.db.execute("SELECT deployment_id FROM runs WHERE id=?", (run_id,)).fetchone()
            if row is None:
                raise NotFound("Run not found")
            snapshot = self.graph.get_state(self.config(run_id))
            state = snapshot.values
            error = self.db.execute("SELECT run_id FROM run_errors WHERE run_id=?", (run_id,)).fetchone()
            status = "failed" if error else state.get("status", "failed")
            if status == "delivered" and state.get("approved") is True:
                with self.db:
                    self.db.execute("INSERT OR IGNORE INTO outbox VALUES (?, ?)",
                                    (run_id, json.dumps(state["artifact"])))
            outbox = self.db.execute("SELECT artifact FROM outbox WHERE run_id=?", (run_id,)).fetchone()
            events = state.get("events", [])
            if error:
                events = [*events, {"step": len(events) + 1, "node": "error", "detail": "Execution failed; no delivery recorded. Use a new event ID to retry."}]
            return {"id": run_id, "deployment_id": row["deployment_id"], "status": status,
                    "events": events, "artifact": state.get("artifact"),
                    "qa": state.get("qa"), "attempt": state.get("attempt", 0),
                    "approval": state.get("approved"), "outbox": json.loads(outbox["artifact"]) if outbox else None}

    def decide(self, run_id, approved):
        with self.lock:
            current = self.get(run_id)
            if current["status"] in ("delivered", "rejected"):
                if current["approval"] is approved:
                    return current
                raise Conflict("Run already decided")
            if current["status"] != "awaiting_approval":
                raise Conflict("Run is not awaiting approval")
            self.graph.invoke(Command(resume=approved), self.config(run_id))
            return self.get(run_id)
