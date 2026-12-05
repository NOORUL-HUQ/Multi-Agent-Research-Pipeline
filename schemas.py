from typing import List, Literal, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field


class ResearchItem(BaseModel):
    """Raw, verifiable fact extracted with source URL."""
    fact: str = Field(description="Direct, verifiable fact, statistic, or data point")
    source_url: str = Field(description="Direct URL where the fact was obtained")


class ResearcherOutput(BaseModel):
    """Output contract for the Researcher Agent."""
    items: List[ResearchItem] = Field(
        default_factory=list,
        description="List of extracted facts with source URLs"
    )
    search_queries_used: List[str] = Field(
        default_factory=list,
        description="Search queries executed during data gathering"
    )


class AnalystOutput(BaseModel):
    """Output contract for the Analyst Agent."""
    status_flag: Literal["DATA_COMPLETE", "DATA_INCOMPLETE"] = Field(
        description="Set to DATA_INCOMPLETE if facts are conflicting or insufficient to draw conclusions; otherwise DATA_COMPLETE."
    )
    analysis_notes: List[str] = Field(
        default_factory=list,
        description="Synthesized key trends and cross-referenced observations strictly derived from research_data."
    )
    missing_data_reasons: Optional[str] = Field(
        default=None,
        description="Detailed explanation of what specific data is missing if status_flag is DATA_INCOMPLETE."
    )


class AgentState(TypedDict):
    """Global state passed across the orchestration graph."""
    query: str
    research_data: List[dict]
    analysis_notes: List[str]
    missing_data_reasons: Optional[str]
    status_flag: Optional[Literal["DATA_COMPLETE", "DATA_INCOMPLETE"]]
    retry_count: int
    max_retries: int
    final_report: str
