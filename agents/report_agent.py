
from agents.agent_utils import ask_llm


class ReportAgent:

    def run(self, question, evidence, papers):

        pmids = [
            paper["pmid"]
            for paper in papers
        ]

        prompt = f"""
You are MediResearch AI's final report generator.

Research question:
{question}

Evidence analysis:
{evidence}

Available source PMIDs:
{pmids}

Generate a professional research report.

Structure:

1. Research Question
2. Executive Summary
3. Key Findings
4. Comparison of Evidence
5. Research Limitations
6. Conclusion
7. References

Rules:

- Cite only the supplied PMIDs.
- Never invent references.
- Do not invent statistics.
- Clearly distinguish evidence from interpretation.
- Mention insufficient evidence when appropriate.
- Do not provide individual medical advice.

Generate the final report.
"""

        return ask_llm(prompt)


report_agent = ReportAgent()
