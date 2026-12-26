
import re


def validate_question(question):

    if not isinstance(question, str):
        raise ValueError("Question must be text.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 3000:
        raise ValueError("Question is too long.")

    return question


def validate_citations(report, papers):

    allowed_pmids = {
        str(paper["pmid"])
        for paper in papers
    }

    cited_pmids = set(
        re.findall(
            r"PMID\s*:\s*(\d+)",
            report,
            re.IGNORECASE
        )
    )

    invalid_pmids = cited_pmids - allowed_pmids

    if invalid_pmids:
        raise ValueError(
            f"Invalid citations detected: {invalid_pmids}"
        )

    return True


def validate_papers(papers):

    if not papers:
        raise ValueError("No research papers available.")

    for paper in papers:

        required_fields = [
            "pmid",
            "title",
            "abstract"
        ]

        for field in required_fields:

            if not paper.get(field):
                raise ValueError(
                    f"Paper missing required field: {field}"
                )

    return True
