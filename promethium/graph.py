"""The original developer → QA loop extended with explicit tools and approval."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from .schema import DeploymentSpec
from .models import triage
from .tools import ToolRegistry

class RunState(TypedDict, total=False):
    run_id: str
    deployment: dict
    event: str
    status: str
    events: list[dict]
    artifact: dict
    attempt: int
    feedback: list[str]
    qa: dict
    approved: bool

def add_event(state: RunState, node: str, detail: str) -> list[dict]:
    events = state.get("events", [])
    return [*events, {"step": len(events) + 1, "node": node, "detail": detail}]

def spec(state: RunState) -> DeploymentSpec:
    return DeploymentSpec.model_validate(state["deployment"])

def intake(state: RunState):
    return {"status": "running", "events": add_event(state, "intake", "Event accepted")}

def choose(state: RunState):
    return spec(state).template

def support(state: RunState):
    config = spec(state).agent
    tools = ToolRegistry(config)
    outcome = triage(config, tools.read_inbox(state["event"]), tools.knowledge())
    artifact = {"type": "support_draft", "category": outcome.category,
                "draft": tools.draft_reply(outcome.draft)}
    return {"artifact": artifact, "events": add_event(state, "support_agent", f"Classified as {outcome.category}; draft prepared")}

def plan(state: RunState):
    return {"attempt": 0, "feedback": [],
            "events": add_event(state, "manager", "Plan: implement count_vowels with five fixed acceptance cases")}

def develop(state: RunState):
    attempt = state.get("attempt", 0) + 1
    tools = ToolRegistry(spec(state).agent)
    code = tools.write_code(attempt, state.get("feedback", []))
    return {"attempt": attempt, "artifact": {"type": "code_fixture", "filename": "count_vowels.py", "code": code},
            "events": add_event(state, "developer", f"Artifact generated, attempt {attempt}")}

def qa(state: RunState):
    result = ToolRegistry(spec(state).agent).run_qa(state["artifact"]["code"])
    return {"qa": result, "feedback": [*state.get("feedback", []), result["feedback"]] if not result["passed"] else state.get("feedback", []),
            "events": add_event(state, "qa", "All acceptance cases passed" if result["passed"] else "QA rejected: " + result["feedback"])}

def after_qa(state: RunState):
    if state["qa"]["passed"]:
        return "prepare_approval"
    return "develop" if state["attempt"] < spec(state).max_attempts else "failed"

def failed(state: RunState):
    return {"status": "failed", "events": add_event(state, "failed", "Retry budget exhausted; no delivery recorded")}

def prepare_approval(state: RunState):
    return {"status": "awaiting_approval", "events": add_event(state, "approval", "Human review required before outbox record")}

def approval(state: RunState):
    # No side effect occurs before the interrupt. Resuming this node is safe.
    response = interrupt({"run_id": state["run_id"], "artifact": state["artifact"], "qa": state.get("qa"),
                          "message": "Record this proposed delivery locally? No email or GitHub push will occur."})
    if type(response) is not bool:
        raise ValueError("Approval must be a boolean")
    return {"approved": response, "status": "approved" if response else "rejected",
            "events": add_event(state, "approval", "Human approved" if response else "Human rejected")}

def finish(state: RunState):
    return {"status": "delivered" if state["approved"] else "rejected",
            "events": add_event(state, "finish", "Approved for local outbox" if state["approved"] else "No delivery")}

def build_graph(checkpointer):
    graph = StateGraph(RunState)
    for name, node in [("intake", intake), ("support", support), ("plan", plan), ("develop", develop),
                       ("qa", qa), ("failed", failed), ("prepare_approval", prepare_approval),
                       ("approval", approval), ("finish", finish)]:
        graph.add_node(name, node)
    graph.add_edge(START, "intake")
    graph.add_conditional_edges("intake", choose, {"support": "support", "software": "plan"})
    graph.add_edge("support", "prepare_approval")
    graph.add_edge("plan", "develop")
    graph.add_edge("develop", "qa")
    graph.add_conditional_edges("qa", after_qa, {"develop": "develop", "prepare_approval": "prepare_approval", "failed": "failed"})
    graph.add_edge("prepare_approval", "approval")
    graph.add_edge("approval", "finish")
    graph.add_edge("finish", END)
    graph.add_edge("failed", END)
    return graph.compile(checkpointer=checkpointer)
