
from typing import TypedDict, List, Dict, Any

from langgraph.graph import StateGraph, START, END

from agents.planner_agent import planner_agent
from agents.literature_agent import literature_agent
from agents.extraction_agent import extraction_agent
from agents.evidence_agent import evidence_agent
from agents.critic_agent import critic_agent
from agents.report_agent import report_agent

from schemas.guardrails import (
    validate_question,
    validate_papers,
    validate_citations
)


# ----------------------------------
# STEP 1: Define shared graph state
# ----------------------------------

class ResearchState(TypedDict, total=False):

    question: str

    plan: str

    papers: List[Dict[str, Any]]

    literature_summary: str

    studies: List[Dict[str, Any]]

    evidence: str

    critique: str

    approved: bool

    score: int

    retries: int

    report: str

    error: str


# ----------------------------------
# STEP 2: Planner node
# ----------------------------------

def planner_node(state: ResearchState):

    print("\n[Planner Agent] Planning research...")

    plan = planner_agent.run(
        state["question"]
    )

    return {
        "plan": plan,
        "retries": 0
    }


# ----------------------------------
# STEP 3: Literature node
# ----------------------------------

# IMPORTANT:
# This node is asynchronous because the Literature
# Agent communicates with the MCP server.

async def literature_node(state: ResearchState):

    print("\n[Literature Agent] Searching PubMed...")

    # Run Literature Agent asynchronously

    result = await literature_agent.run_with_papers(
        state["question"]
    )

    papers = result["papers"]

    if not papers:

        return {
            "papers": [],
            "literature_summary": result["summary"],
            "error": "No research papers found."
        }

    # Validate retrieved research papers

    validate_papers(papers)

    return {
        "papers": papers,
        "literature_summary": result["summary"]
    }


# ----------------------------------
# STEP 4: Extraction node
# ----------------------------------

def extraction_node(state: ResearchState):

    print("\n[Extraction Agent] Extracting study details...")

    studies = extraction_agent.run(
        state["papers"]
    )

    return {
        "studies": studies
    }


# ----------------------------------
# STEP 5: Evidence node
# ----------------------------------

def evidence_node(state: ResearchState):

    print("\n[Evidence Agent] Analyzing evidence...")

    evidence = evidence_agent.run(
        question=state["question"],
        studies=state["studies"],
        critique=state.get("critique", "")
    )

    return {
        "evidence": evidence
    }


# ----------------------------------
# STEP 6: Critic node
# ----------------------------------

def critic_node(state: ResearchState):

    print("\n[Critic Agent] Reviewing research...")

    result = critic_agent.run(
        state["question"],
        state["evidence"]
    )

    return {
        "approved": result["approved"],
        "score": result["score"],
        "critique": result["feedback"],
        "retries": state.get("retries", 0) + 1
    }


# ----------------------------------
# STEP 7: Conditional routing
# ----------------------------------

def critic_router(state: ResearchState):

    if state["approved"]:
        return "report"

    if state["retries"] >= 2:
        return "report"

    return "evidence"


# ----------------------------------
# STEP 8: Final report node
# ----------------------------------

def report_node(state: ResearchState):

    print("\n[Report Agent] Generating final report...")

    if state.get("error"):

        return {
            "report": state["error"]
        }

    report = report_agent.run(
        question=state["question"],
        evidence=state["evidence"],
        papers=state["papers"]
    )

    # Citation guardrail

    validate_citations(
        report,
        state["papers"]
    )

    return {
        "report": report
    }


# ----------------------------------
# STEP 9: Build LangGraph
# ----------------------------------

graph_builder = StateGraph(ResearchState)


graph_builder.add_node("planner", planner_node)

graph_builder.add_node("literature", literature_node)

graph_builder.add_node("extraction", extraction_node)

graph_builder.add_node("evidence", evidence_node)

graph_builder.add_node("critic", critic_node)

graph_builder.add_node("report", report_node)


# Define execution order

graph_builder.add_edge(START, "planner")

graph_builder.add_edge("planner", "literature")


# Literature node decides whether papers are available

graph_builder.add_conditional_edges(
    "literature",
    lambda state: (
        "report" if state.get("error")
        else "extraction"
    ),
    {
        "report": "report",
        "extraction": "extraction"
    }
)


graph_builder.add_edge("extraction", "evidence")

graph_builder.add_edge("evidence", "critic")


# Critic decides the next step

graph_builder.add_conditional_edges(
    "critic",
    critic_router,
    {
        "evidence": "evidence",
        "report": "report"
    }
)


graph_builder.add_edge("report", END)


# ----------------------------------
# STEP 10: Compile graph
# ----------------------------------

research_graph = graph_builder.compile()


# ----------------------------------
# STEP 11: Public execution function
# ----------------------------------

async def run_research(question):

    # Validate user question

    question = validate_question(question)

    initial_state = {
        "question": question,
        "retries": 0
    }

    # IMPORTANT:
    # Use ainvoke() because the graph contains
    # an asynchronous Literature node.

    result = await research_graph.ainvoke(
        initial_state
    )

    return result
