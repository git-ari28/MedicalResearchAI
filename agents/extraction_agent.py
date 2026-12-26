
import json
import re

from agents.agent_utils import ask_llm

from schemas.research_schema import ExtractionResult


class ExtractionAgent:

    def run(self, papers):

        if not papers:
            return []

        paper_context = ""

        for paper in papers:

            paper_context += f"""
PMID: {paper['pmid']}
Title: {paper['title']}
Abstract: {paper['abstract']}

-------------------------
"""

        prompt = f"""
You are a scientific research data extraction agent.

Extract structured information from the papers below.

For every paper extract:

- pmid
- study_design
- objective
- population
- method
- findings
- limitations

IMPORTANT:

1. Use only the supplied paper information.
2. Do not invent missing information.
3. Use empty strings when information is unavailable.
4. Preserve the original PMID.
5. Return ONLY valid JSON.

Required format:

{{
    "studies": [
        {{
            "pmid": "12345",
            "study_design": "",
            "objective": "",
            "population": "",
            "method": "",
            "findings": "",
            "limitations": ""
        }}
    ]
}}

Research papers:

{paper_context}
"""

        response = ask_llm(prompt)

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL
        )

        if not match:
            raise ValueError(
                "Extraction Agent returned invalid JSON."
            )

        result = ExtractionResult.model_validate_json(
            match.group()
        )

        # Verify that the LLM has not invented PMIDs.
        allowed_pmids = {
            paper["pmid"] for paper in papers
        }

        for study in result.studies:

            if study.pmid not in allowed_pmids:
                raise ValueError(
                    f"Unknown PMID: {study.pmid}"
                )

        return [
            study.model_dump()
            for study in result.studies
        ]


extraction_agent = ExtractionAgent()
