from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.core.enums import RunType, AgentRunStatus


class AgentRunTraceResponse(BaseModel):
    run_id: str
    ticket_id: str | None
    run_type: RunType
    status: AgentRunStatus
    retrieved_doc_ids: list
    tool_calls: list
    guardrail_results: dict[str, Any]
    created_at: datetime

    model_provider: str | None
    model_name: str | None
    prompt_version: str | None
    latency_ms: int | None
    token_usage: dict[str, Any] | None
    cost_estimate: float | None

    model_config = ConfigDict(from_attributes=True)

class AgentRunListResponse(BaseModel):
    total: int
    runs: list[AgentRunTraceResponse]
