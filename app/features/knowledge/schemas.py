
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class KnowledgeDocumentInput(BaseModel):
    doc_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    source_path: str = Field(min_length=1)
    audience: str = "support_agent"

    @field_validator("doc_id", "title", "content", "source_path")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty or whitespace")
        return value.strip()


class KnowledgeIngestRequest(BaseModel):
    documents: list[KnowledgeDocumentInput] = Field(min_length=1)


class KnowledgeIngestResponse(BaseModel):
    ingested: int
    document_ids: list[str]


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Query cannot be empty")
        return value.strip()


class KnowledgeSearchResult(BaseModel):
    doc_id: str
    title: str
    snippet: str
    score: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    results: list[KnowledgeSearchResult]


# ---------------------------------
# Document listing and detail
# ---------------------------------

class KnowledgeDocumentSummary(BaseModel):
    doc_id: str
    title: str
    source_path: str
    version: int
    audience: str
    updated_at: datetime


class KnowledgeDocumentListResponse(BaseModel):
    documents: list[KnowledgeDocumentSummary]
    total: int


class KnowledgeDocumentDetailResponse(KnowledgeDocumentSummary):
    content: str


# ---------------------------------
# Documents retrieved for a ticket
# ---------------------------------

class RetrievedDocumentInfo(BaseModel):
    doc_id: str
    title: str
    source_path: str
    version: int
    audience: str


class TicketDocumentRunResponse(BaseModel):
    run_id: str
    run_type: str
    created_at: datetime
    retrieved_doc_ids: list[str]
    documents: list[RetrievedDocumentInfo]


class TicketRetrievedDocumentsResponse(BaseModel):
    ticket_id: str
    runs: list[TicketDocumentRunResponse]
