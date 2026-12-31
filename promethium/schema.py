from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

ToolName = Literal["read_inbox", "knowledge", "draft_reply", "write_code", "run_qa"]
SkillName = Literal["classify", "draft", "develop", "review"]
Provider = Literal["demo", "claude", "openai"]
Template = Literal["support", "software"]

class AgentSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=80, pattern=r"\S")
    role: str = Field(min_length=1, max_length=1000)
    model: Provider = "demo"
    skills: set[SkillName]
    tools: set[ToolName]

class DeploymentSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=80)
    template: Template
    agent: AgentSpec
    max_attempts: int = Field(default=2, ge=1, le=3)

    @model_validator(mode="after")
    def check_capabilities(self):
        required = {
            "support": ({"classify", "draft"}, {"read_inbox", "knowledge", "draft_reply"}),
            "software": ({"develop", "review"}, {"write_code", "run_qa"}),
        }
        skills, tools = required[self.template]
        if not skills <= self.agent.skills or not tools <= self.agent.tools:
            raise ValueError("The selected workflow requires its listed skills and tool permissions")
        if self.template == "software" and self.agent.model != "demo":
            raise ValueError("The software example uses only trusted deterministic code fixtures")
        return self

class Invocation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event: str = Field(min_length=1, max_length=4000)
    event_id: str = Field(min_length=1, max_length=128)

class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    approved: bool

class Triage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: Literal["billing", "account", "technical", "general"]
    draft: str = Field(min_length=1, max_length=1500)
