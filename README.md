<div align="center">

# Promethium

**Generative Agents as a Service (GAAS)**

Design agents. Connect them to your workflows. Deploy.

[Portfolio](https://sohaibasif-com.vercel.app/) · IIUI AI competition winner

<img src="media/workflow.gif" width="900" alt="Promethium multi-agent workflow: planning, specialist agents, quality assurance and delivery"/>

</div>

Promethium is an agentic AI platform designed to make building and deploying custom agents accessible. Rather than rebuilding an assistant for every task, teams define reusable agents, choose their capabilities and connect them to the processes they already use.

## Design your own agents

<p align="center"><img src="media/agent-studio.gif" width="900" alt="Agent Studio: a model, tool and skill emerge from recessed slots to configure a reusable support agent"/></p>

Define an agent's role, choose its model and attach the tools and skills it needs. A reusable configuration keeps its responsibilities and permissions explicit, so it can be used in more than one workflow.

## Deploy into your workflows

<p align="center"><img src="media/deployable-agents.gif" width="900" alt="A support triage agent receives an email, produces a billing draft and requests human approval"/></p>

Connect an agent to an event or another system. In this support-triage example, an incoming email triggers the agent, which classifies the request and prepares a draft for human approval before an external action can occur.

## Under the hood

- **Agent configuration:** role, model, skills and permitted tools.
- **Orchestration:** shared state, specialist handoffs, quality checks and conditional retries.
- **Deployment:** event-driven integrations, execution history and approval gates.

The original prototype explored developer-to-QA routing with LangGraph. This repository adds a clean, independently implemented **runnable local reference**: configurable agent specifications, a visual studio, immutable deployments, durable workflow checkpoints, tool allowlists, bounded QA retries and a human approval gate. The animated workflows illustrate the broader design; they are not recordings of live integrations.

## Run the reference

No API key is needed. With [uv](https://docs.astral.sh/uv/) and Python 3.11+:

```bash
uv sync --locked
uv run uvicorn promethium.api:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** to design an agent, publish a deployment, invoke an example event and approve or reject its proposed delivery.

Two runnable workflows:

- **Support triage:** configure the role, model, skills and tools; classify a synthetic email and prepare a draft for review.
- **Developer → QA:** produce a trusted deterministic code fixture, discover a failing acceptance case, revise it and re-run tests before approval.

```bash
uv run python -m promethium.cli support
uv run python -m promethium.cli software
uv run pytest -q
```

[Architecture and API](docs/architecture.md) · [Support configuration](examples/support.json) · [Software configuration](examples/software.json)

The reference uses Python, LangGraph, FastAPI and SQLite. It defaults to a deterministic demo; optional Claude/OpenAI adapters require explicit opt-in and environment variables (see `.env.example`). The outbox is local: no emails are sent or GitHub commits pushed. Do not expose this unauthenticated local demo to the public internet. The technology strip reflects the original platform design.

<p align="center"><img src="media/tech-stack.gif" width="520" alt="Sohaib Asif, Promethium technology design: Claude, LangGraph, LangChain, Python, OpenAI and Meta"/></p>
