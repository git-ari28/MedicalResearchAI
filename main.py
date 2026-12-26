
import asyncio

from workflow.research_graph import run_research


print("=" * 55)
print("          Welcome to MediResearch AI")
print("=" * 55)


async def main():

    question = input(
        "\nEnter your research question: "
    )

    try:

        # Execute LangGraph asynchronously
        result = await run_research(question)

        print("\n")
        print("=" * 55)

        print("         MEDIRESEARCH AI REPORT")

        print("=" * 55)

        print(result.get("report", "No report generated."))

        print("\n")
        print(
            "Research papers retrieved:",
            len(result.get("papers", []))
        )

        print(
            "Critic score:",
            result.get("score", "N/A")
        )

        print("=" * 55)

    except Exception as error:

        print("\nSomething went wrong:")
        print(error)


if __name__ == "__main__":

    asyncio.run(main())
