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

An early prototype explored developer-to-QA routing with LangGraph. This public repository showcases the platform's design and intended architecture; the animated workflows are illustrative demonstrations, not recordings of live integrations.

<p align="center"><img src="media/tech-stack.gif" width="520" alt="Sohaib Asif, Promethium technology design: Claude, LangGraph, LangChain, Python, OpenAI and Meta"/></p>
