
from schemas.research_schema import ResearchPaper
from pydantic import ValidationError


# Valid paper
paper = {
    "pmid": "12345",
    "title": "AI in Healthcare",
    "journal": "Medical Journal",
    "year": "2025",
    "doi": "",
    "abstract": "Research about AI in healthcare."
}

try:
    result = ResearchPaper.model_validate(paper)
    print("Valid paper!")
    print(result.model_dump())

except ValidationError as error:
    print(error)


# Invalid paper
invalid_paper = {
    "pmid": "",
    "title": "",
    "journal": "Medical Journal",
    "year": "2025"
}

try:
    result = ResearchPaper.model_validate(invalid_paper)
    print("Valid paper!")

except ValidationError as error:
    print("\nValidation errors:")
    print(error)
