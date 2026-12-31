from .schema import AgentSpec, DeploymentSpec

def support_template():
    return DeploymentSpec(name="Support triage", template="support", agent=AgentSpec(
        name="Support triage agent", role="Classify inbound support requests and draft replies for review.",
        skills={"classify", "draft"}, tools={"read_inbox", "knowledge", "draft_reply"}))

def software_template():
    return DeploymentSpec(name="Developer and QA", template="software", agent=AgentSpec(
        name="Software delivery team", role="Implement the fixed count_vowels fixture and revise after QA feedback.",
        skills={"develop", "review"}, tools={"write_code", "run_qa"}))
