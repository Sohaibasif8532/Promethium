"""Local API and Agent Studio. Bind to loopback; this demo has no authentication."""
from contextlib import asynccontextmanager
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from .schema import DeploymentSpec, Invocation, Approval
from .service import Service, Conflict, NotFound
from .templates import support_template, software_template
from .models import available_models

def create_app(db_path=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.service = Service(db_path or os.getenv("PROMETHIUM_DB", "promethium.sqlite3"))
        try:
            yield
        finally:
            app.state.service.close()

    app = FastAPI(title="Promethium • Agent Studio", lifespan=lifespan)

    def safe(fn, *args):
        try:
            return fn(*args)
        except NotFound as exc:
            raise HTTPException(404, str(exc)) from None
        except Conflict as exc:
            raise HTTPException(409, str(exc)) from None
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        except Exception:
            # Provider errors may carry sensitive details. Do not expose them.
            raise HTTPException(500, "The run failed; check local configuration and retry with a new event ID.") from None

    @app.get("/")
    def index():
        return FileResponse(Path(__file__).parent / "static" / "index.html")

    @app.get("/api/templates")
    def templates():
        return {"templates": [support_template(), software_template()], "models": available_models()}

    @app.get("/api/deployments")
    def list_deployments():
        return app.state.service.deployments()

    @app.post("/api/deployments", status_code=201)
    def deploy(spec: DeploymentSpec):
        return safe(app.state.service.deploy, spec)

    @app.post("/api/deployments/{deployment_id}/invoke")
    def invoke(deployment_id: str, event: Invocation):
        return safe(app.state.service.run, deployment_id, event.event_id, event.event)

    @app.get("/api/runs/{run_id}")
    def get_run(run_id: str):
        return safe(app.state.service.get, run_id)

    @app.post("/api/runs/{run_id}/decision")
    def decision(run_id: str, body: Approval):
        return safe(app.state.service.decide, run_id, body.approved)

    return app

app = create_app()
