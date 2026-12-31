# Reference architecture

This is a clean, independently implemented local reference based on Promethium's original design and early developer–QA LangGraph prototype. It is not the original private archive or a production service.

```mermaid
flowchart LR
  Config[Agent specification] --> Deploy[Immutable deployment snapshot]
  Deploy --> Invoke[Event ID + input]
  Invoke --> Intake
  Intake -->|support| Triage[Support agent]
  Intake -->|software fixture| Manager[Manager]
  Manager --> Developer --> QA[QA tests]
  QA -->|failed; retries remain| Developer
  QA -->|retry limit reached| Failed[Failed / no side effect]
  QA -->|passed| Review[Human review]
  Triage --> Review
  Review -->|reject| Stop[Rejected]
  Review -->|approve| Outbox[Local outbox]
```

## Boundaries

- Each deployment stores a validated snapshot of the agent's role, model, skills and allowed tools.
- A new event ID produces one run. Reusing the same ID and payload returns that run; conflicting input receives 409.
- LangGraph stores run state using a SQLite checkpoint. Human review interrupts the graph before any output enters the outbox; approval resumes the graph.
- The outbox has one record per run, enforced by a unique primary key. Approved drafts are records, not real emails or commits.
- The developer template restores the early prototype's QA feedback loop. Its deterministic fixtures intentionally fail an uppercase test before a correction; QA checks the artifact against five acceptance cases, not the task prompt alone. The executor accepts only two fixed, reviewed demo code strings. It never runs arbitrary model-generated code.
- The demo model is deterministic and does not interpret open-ended role instructions. Optional Claude and OpenAI adapters accept a configurable role and return a validated support draft, only when the operator explicitly configures and enables live AI. The software fixture does not call those models.
- The reference uses a single local application process and has no user authentication, org isolation, production scheduling, secure background worker, or live connector. Do not expose it to the public internet. Use synthetic data and never put real credentials in prompts or the repository.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/templates` | List supported templates and configured model options |
| GET | `/api/deployments` | List local deployments |
| POST | `/api/deployments` | Publish a validated immutable configuration |
| POST | `/api/deployments/{id}/invoke` | Invoke with an event ID and payload |
| GET | `/api/runs/{id}` | Inspect status, execution trace, artifact, QA results, outbox |
| POST | `/api/runs/{id}/decision` | Resume a pending human decision |

The UI at `/` uses these endpoints directly. FastAPI also exposes OpenAPI documentation at `/docs`.
