
import json

from mcp.server.fastmcp import FastMCP

from tools.pubmed_tools import (
    search_pubmed,
    fetch_paper_details
)


# 1. Create the MCP server

mcp = FastMCP("MediResearch-PubMed")


# 2. Create the PubMed search tool

@mcp.tool()
def pubmed_search(
    query: str,
    max_results: int = 5
) -> str:

    """
    Search PubMed for scientific research papers.

    Args:
        query: Research topic to search.
        max_results: Maximum number of papers.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10.")

    paper_ids = search_pubmed(
        query,
        max_results
    )

    return json.dumps(paper_ids)


# 3. Create the paper details tool

@mcp.tool()
def pubmed_fetch_details(
    paper_ids: list[str]
) -> str:

    """
    Fetch paper titles, abstracts, journals and metadata.

    Args:
        paper_ids: List of PubMed IDs.
    """

    if len(paper_ids) > 10:
        raise ValueError("Maximum 10 paper IDs allowed.")

    papers = fetch_paper_details(paper_ids)

    return json.dumps(papers)


# 4. Start the MCP server

if __name__ == "__main__":

    

    mcp.run(transport="stdio")
