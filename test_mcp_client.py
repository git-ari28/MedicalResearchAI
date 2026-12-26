import asyncio

from tools.mcp_client import (
    execute_tool
)


async def main():

    print("\nTesting MCP PubMed Search...")

    # Call first MCP tool

    paper_ids = await execute_tool(
        "pubmed_search",
        {
            "query": "Alzheimer's disease AND Artificial Intelligence",
            "max_results": 5
        }
    )

    print("\nRetrieved Paper IDs:")

    print(paper_ids)


    # Call second MCP tool

    if paper_ids:

        print("\nFetching paper details...")

        papers = await execute_tool(
            "pubmed_fetch_details",
            {
                "paper_ids": paper_ids
            }
        )

        print("\nRetrieved Papers:")

        for paper in papers:

            print("\nTitle:", paper["title"])

            print("PMID:", paper["pmid"])

            print("Journal:", paper["journal"])


if __name__ == "__main__":

    asyncio.run(main())
