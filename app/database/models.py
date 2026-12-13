
"""Import every SQLAlchemy model so it is registered in Base.metadata."""

from app.features.actions.model import ToolActionCatalog, ToolActionRequest
from app.features.ai_assistant.draft.model import DraftReply
from app.features.ai_assistant.triage.model import TriageResult
from app.features.ai_assistant.agent_run.model import AgentRunTrace
from app.features.approvals.model import Approval
from app.features.customers.model import Customer, User
from app.features.evaluations.model import EvalCase, EvalRun
from app.features.knowledge.model import KnowledgeChunk, KnowledgeDocument
from app.features.orders.model import Order
from app.features.tickets.model import Ticket

__all__ = [
    "AgentRunTrace",
    "Approval",
    "Customer",
    "DraftReply",
    "EvalCase",
    "EvalRun",
    "KnowledgeChunk",
    "KnowledgeDocument",
    "Order",
    "Ticket",
    "ToolActionCatalog",
    "ToolActionRequest",
    "TriageResult",
    "User",
]
