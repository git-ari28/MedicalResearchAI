from agents.agent_utils import ask_llm


class EvidenceAgent:

    def run(
        self,
        question,
        studies,
        critique=""
    ):

        prompt = f"""
You are the Evidence Analysis Agent
of MediResearch AI.

Research question:
{question}

Extracted study information:
{studies}

Previous critic feedback:
{critique}

Your responsibilities:

1. Identify common findings.
2. Identify conflicting findings.
3. Compare research methodologies.
4. Identify limitations.
5. Distinguish strong evidence from weak evidence.
6. Do not invent statistics.
7. Cite studies using their PMIDs.
8. Do not make unsupported clinical claims.

Produce a structured evidence analysis.

Clearly mention when available information
is insufficient to reach a conclusion.
"""

        return ask_llm(prompt)


evidence_agent = EvidenceAgent()
