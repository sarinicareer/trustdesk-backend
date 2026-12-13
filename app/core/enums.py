from enum import Enum


class CustomerTier(str, Enum):
    GOLD = "gold"
    STANDARD = "standard"
    SILVER = "silver"

class UserRole(str, Enum):
    SUPPORT_AGENT = "support_agent"
    SUPPORT_MANAGER = "support_manager"
    ADMIN = "admin"

class OrderStatus(str, Enum):
    DELIVERED = "delivered"
    IN_TRANSIT = "in_transit"


class PaymentStatus(str, Enum):
    PAID = "paid"


class TicketChannel(str, Enum):
    EMAIL = "email"
    CHAT = "chat"


class TicketStatus(str, Enum):
    OPEN = "open"


class TicketCategory(str, Enum):
    REFUND = "refund"
    SHIPPING = "shipping"
    WARRANTY = "warranty"
    ACCOUNT_SECURITY = "account_security"
    GENERAL = "general"
    BILLING = "billing"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketSentiment(str, Enum):
    NEUTRAL = "neutral"
    FRUSTRATED = "frustrated"
    WORRIED = "worried"


class DraftReplyStatus(str, Enum):
    GENERATED = "generated"
    EDITED = "edited"
    APPROVED = "approved"
    REJECTED = "rejected"
    SENT = "sent"


class ToolActionStatus(str, Enum):
    REQUESTED = "requested"
    APPROVAL_REQUIRED = "approval_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ApprovalDecision(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_CHANGES = "needs_changes"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RunType(str, Enum):
    TRIAGE = "triage"
    DRAFT_REPLY = "draft_reply"
    TOOL_RECOMMENDATION = "tool_recommendation"
    EVAL_CASE = "eval_case"

class AgentRunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ModelProvider(str, Enum):
    OPENAI = "openai"
    AZURE_OPENAI = "azure_openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    LOCAL = "local"