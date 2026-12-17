
from typing import Literal
from pydantic import BaseModel, Field


class ResearchPaper(BaseModel):

    pmid: str = Field(min_length=1)

    title: str = Field(min_length=1)

    journal: str = Field(min_length=1)

    year: str = Field(min_length=1)

    doi: str = ""

    abstract: str = ""

class ToolDecision(BaseModel):

    action: Literal["search_pubmed", "final_answer"]

    query: str = ""

    max_results: int = Field(default=5, ge=1, le=10)
