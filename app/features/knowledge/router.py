
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.knowledge.schemas import (
    KnowledgeIngestRequest,
    KnowledgeIngestResponse,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    KnowledgeDocumentListResponse,
    KnowledgeDocumentDetailResponse,
    TicketRetrievedDocumentsResponse,
)

from app.features.knowledge.service import (
    ingest_documents,
    search_knowledge,
    list_knowledge_documents,
    get_knowledge_document,
    get_ticket_retrieved_documents,
)

from app.features.customers.model import User
from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge Base"],
)


# Ingest documents - Admin only
@router.post(
    "/ingest",
    response_model=KnowledgeIngestResponse,
)
def ingest_knowledge_documents(
    request: KnowledgeIngestRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_access("admin")),
):
    return ingest_documents(db, request)


# Search knowledge base - All employees
@router.post(
    "/search",
    response_model=KnowledgeSearchResponse,
)
def search_knowledge_documents(
    request: KnowledgeSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return search_knowledge(db, request)


# List all documents - All employees
@router.get(
    "/documents",
    response_model=KnowledgeDocumentListResponse,
)
def list_documents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return list_knowledge_documents(db, skip, limit)


# Get single document with Markdown content - All employees
@router.get(
    "/documents/{document_id}",
    response_model=KnowledgeDocumentDetailResponse,
)
def get_document_details(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return get_knowledge_document(db, document_id)


# Get documents retrieved for a ticket - All employees
@router.get(
    "/tickets/{ticket_id}/documents",
    response_model=TicketRetrievedDocumentsResponse,
)
def get_ticket_documents(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return get_ticket_retrieved_documents(db, ticket_id)
