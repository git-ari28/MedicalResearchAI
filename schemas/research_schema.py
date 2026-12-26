
from typing import Literal
from typing import List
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

class StudyExtraction(BaseModel):

    pmid: str

    study_design: str = ""

    objective: str = ""

    population: str = ""

    method: str = ""

    findings: str = ""

    limitations: str = ""


class ExtractionResult(BaseModel):

    studies: List[StudyExtraction]
