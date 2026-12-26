
import re

from pydantic import ValidationError

from llm_service import llm_service

# OLD APPROACH: Direct PubMed API calls
# Keeping this for comparison and future reference.

# from tools.pubmed_tools import (
#     search_pubmed,
#     fetch_paper_details
# )

# NEW APPROACH: Using MCP Client
from tools.mcp_client import call_mcp_tool

from schemas.research_schema import ToolDecision


class LiteratureAgent:

    def __init__(self):
        self.llm = llm_service

    # -----------------------------------------
    # STEP 1: Ask LLM to decide which tool to use
    # -----------------------------------------

    def decide_action(self, question):

        prompt = f"""
You are the research planning component of MediResearch AI.

Your task is to convert the user's research question
into a focused PubMed search query.

IMPORTANT RULES:

1. Preserve the main disease, condition, or research topic.
2. Preserve the relationship between the topic and AI,
   if the user asks about AI applications.
3. NEVER replace a specific topic with a broad keyword.
4. Do not remove important context from the question.
5. Include relevant synonyms only when appropriate.
6. Return a maximum of 10 results.

Return ONLY valid JSON.

Example:

User question:
Find papers about AI in Alzheimer's disease detection.

Correct response:

{{
    "action": "search_pubmed",
    "query": "Alzheimer Disease AND Artificial Intelligence AND Detection",
    "max_results": 5
}}

Allowed actions:
- search_pubmed
- final_answer

If the question is about scientific literature,
choose search_pubmed.

If it does not require literature retrieval,
choose final_answer.

For final_answer, use:
- query: ""
- max_results: 0

User question:
{question}
"""

        result = self.llm.generate_response(prompt)

        response_text = result["response"]

        print("\nLLM Decision Response:")
        print(response_text)

        # Extract JSON from LLM response

        match = re.search(
            r"\{.*\}",
            response_text,
            re.DOTALL
        )

        if not match:
            raise ValueError(
                "LLM did not return a valid JSON object."
            )

        # Validate JSON using Pydantic

        try:

            decision = ToolDecision.model_validate_json(
                match.group()
            )

        except ValidationError as error:

            raise ValueError(
                f"Invalid tool decision: {error}"
            ) from error

        # Validate selected action

        if decision.action not in [
            "search_pubmed",
            "final_answer"
        ]:
            raise ValueError(
                f"Unsupported action: {decision.action}"
            )

        # Validate PubMed query

        if decision.action == "search_pubmed":

            if not decision.query.strip():
                raise ValueError(
                    "PubMed search query cannot be empty."
                )

            if decision.max_results < 1:
                raise ValueError(
                    "max_results must be at least 1 for PubMed search."
                )

        return decision

    # -----------------------------------------
    # STEP 2: Search PubMed
    # -----------------------------------------

    # OLD APPROACH: Direct PubMed API integration
    # The Literature Agent directly called Python functions.

    # def search_research_papers(self, query, max_results):

    #     print("\nSearching PubMed directly...")

    #     paper_ids = search_pubmed(
    #         query,
    #         max_results=max_results
    #     )

    #     if not paper_ids:
    #         print("\nNo matching papers found.")
    #         return []

    #     papers = fetch_paper_details(paper_ids)

    #     print("\nPapers retrieved:", len(papers))

    #     return papers

    # -----------------------------------------
    # NEW APPROACH: Search PubMed through MCP
    # -----------------------------------------

    async def search_research_papers(self, query, max_results):

        print("\nSearching PubMed through MCP...")

        # MCP TOOL 1: Search PubMed

        paper_ids = await call_mcp_tool(
            "pubmed_search",
            {
                "query": query,
                "max_results": max_results
            }
        )

        if not paper_ids:

            print("\nNo matching papers found.")

            return []

        print("\nPaper IDs retrieved:", len(paper_ids))

        # MCP TOOL 2: Fetch paper details

        papers = await call_mcp_tool(
            "pubmed_fetch_details",
            {
                "paper_ids": paper_ids
            }
        )

        if not papers:

            print("\nNo paper details retrieved.")

            return []

        print("\nResearch papers retrieved:", len(papers))

        return papers

    # -----------------------------------------
    # STEP 3: Prepare research context
    # -----------------------------------------

    def prepare_research_context(self, papers):

        research_context = ""

        for paper in papers:

            research_context += f"""
PMID: {paper.get('pmid', 'Not available')}
Title: {paper.get('title', 'Not available')}
Journal: {paper.get('journal', 'Not available')}
Year: {paper.get('year', 'Not available')}
DOI: {paper.get('doi', 'Not available')}
Abstract: {paper.get('abstract', 'Not available')}

--------------------------------
"""

        return research_context

    # -----------------------------------------
    # STEP 4: Summarize research papers
    # -----------------------------------------

    def summarize_research(self, question, papers):

        research_context = self.prepare_research_context(
            papers
        )

        summary_prompt = f"""
You are MediResearch AI, a scientific literature
research assistant.

Answer the user's research question using ONLY
the research paper information provided below.

Instructions:

1. Summarize the relevant findings.
2. Identify common themes across the papers.
3. Mention limitations only when supported by the papers.
4. Do not invent research findings.
5. Cite sources using their PMID.
6. Mention when an abstract does not provide enough
   information to answer a question.
7. Clearly distinguish reported findings from your
   interpretation.
8. Flag retracted publications if the supplied metadata
   identifies them as retracted.
9. This is literature research, not medical advice.

User's research question:

{question}

Retrieved research papers:

{research_context}

Prepare a clear and structured research summary.
"""

        print("\nGenerating research summary...")

        result = self.llm.generate_response(
            summary_prompt
        )

        return result["response"]

    # -----------------------------------------
    # STEP 5: Main agent execution
    # -----------------------------------------

    async def run(self, question):

        if not question or not question.strip():

            raise ValueError(
                "Research question cannot be empty."
            )

        print("\nLiterature Agent is thinking...")

        # Ask LLM to select an action

        decision = self.decide_action(question)

        print("\nSelected action:", decision.action)

        # ACTION 1: Normal LLM response

        if decision.action == "final_answer":

            result = self.llm.generate_response(question)

            return result["response"]

        # ACTION 2: Search scientific literature

        if decision.action == "search_pubmed":

            papers = await self.search_research_papers(
                decision.query,
                decision.max_results
            )

            if not papers:

                return (
                    "No research papers were found "
                    "for your query. Try changing "
                    "your research question."
                )

            # Generate research summary

            summary = self.summarize_research(
                question,
                papers
            )

            return summary

    # -----------------------------------------
    # STEP 6: Run agent and return papers too
    # -----------------------------------------

    async def run_with_papers(self, question):

        if not question or not question.strip():

            raise ValueError(
                "Research question cannot be empty."
            )

        print("\nLiterature Agent is thinking...")

        decision = self.decide_action(question)

        if decision.action == "final_answer":

            result = self.llm.generate_response(question)

            return {
                "papers": [],
                "summary": result["response"]
            }

        papers = await self.search_research_papers(
            decision.query,
            decision.max_results
        )

        if not papers:

            return {
                "papers": [],
                "summary": "No research papers found."
            }

        summary = self.summarize_research(
            question,
            papers
        )

        return {
            "papers": papers,
            "summary": summary
        }


# -----------------------------------------
# Create reusable Literature Agent
# -----------------------------------------

literature_agent = LiteratureAgent()
