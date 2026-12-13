
from sqlalchemy import delete, select, func
from sqlalchemy.orm import Session

from app.features.knowledge.model import (
    KnowledgeDocument,
    KnowledgeChunk,
)

from app.features.ai_assistant.agent_run.model import AgentRunTrace


def get_document(db: Session, doc_id: str):
    return db.get(KnowledgeDocument, doc_id)


def save_document(db: Session, document: KnowledgeDocument):
    db.add(document)
    db.flush()
    return document


def delete_document_chunks(db: Session, doc_id: str):
    db.execute(
        delete(KnowledgeChunk).where(
            KnowledgeChunk.doc_id == doc_id
        )
    )


def save_chunks(db: Session, chunks: list[KnowledgeChunk]):
    db.add_all(chunks)
    db.flush()


def get_all_chunks_with_documents(db: Session):
    statement = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(
            KnowledgeDocument,
            KnowledgeChunk.doc_id == KnowledgeDocument.doc_id,
        )
    )

    return db.execute(statement).all()


# ---------------------------------
# List all knowledge documents
# ---------------------------------

def get_all_documents(db: Session, skip: int = 0, limit: int = 20):
    statement = (
        select(KnowledgeDocument)
        .order_by(KnowledgeDocument.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def count_documents(db: Session) -> int:
    statement = select(func.count()).select_from(KnowledgeDocument)
    return db.scalar(statement) or 0


# ---------------------------------
# Get documents by IDs
# ---------------------------------

def get_documents_by_ids(
    db: Session,
    document_ids: list[str],
):
    if not document_ids:
        return []

    statement = select(KnowledgeDocument).where(
        KnowledgeDocument.doc_id.in_(document_ids)
    )

    return list(db.scalars(statement).all())


# ---------------------------------
# Get retrieval traces for a ticket
# ---------------------------------

def get_ticket_document_runs(db: Session, ticket_id: str):
    statement = (
        select(AgentRunTrace)
        .where(AgentRunTrace.ticket_id == ticket_id)
        .order_by(AgentRunTrace.created_at.desc())
    )

    return list(db.scalars(statement).all())
