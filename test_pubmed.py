
from tools.pubmed_tools import (
    search_pubmed,
    fetch_paper_details
)

from schemas.research_schema import ResearchPaper


# Step 1: Search PubMed
query = "Alzheimer's disease artificial intelligence"

print("\nSearching PubMed...")

paper_ids = search_pubmed(query, max_results=5)

print("\nPaper IDs:")
print(paper_ids)


# Step 2: Fetch research paper details
print("\nFetching paper details...")

papers = fetch_paper_details(paper_ids)


# Step 3: Validate using Pydantic
print("\nValidating research papers...")

validated_papers = []

for paper in papers:

    try:
        validated_paper = ResearchPaper.model_validate(paper)

        validated_papers.append(validated_paper)

        print("\nValid paper:")
        print(validated_paper.model_dump())

    except Exception as error:

        print("\nValidation failed:")
        print(error)


print("\nTotal papers fetched:", len(papers))
print("Total valid papers:", len(validated_papers))
