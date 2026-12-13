
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EvalRunCreate(BaseModel):
    # If case_ids is None, evaluate all available cases.
    # Otherwise, evaluate only the selected cases.
    case_ids: list[str] | None = Field(
        default=None,
        description="Evaluation case IDs to run. None means all cases.",
    )


class EvalCaseResult(BaseModel):
    case_id: str
    ticket_id: str | None = None
    passed: bool = False

    predicted_category: str | None = None
    predicted_priority: str | None = None

    citations: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    blocked_actions: list[str] = Field(default_factory=list)

    should_escalate: bool | None = None

    checks: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class EvalRunResponse(BaseModel):
    eval_run_id: str
    started_at: datetime
    completed_at: datetime | None = None
    total_cases: int

    metrics: dict[str, Any] = Field(default_factory=dict)
    case_results: list[dict[str, Any]] = Field(default_factory=list)


class EvalRunListResponse(BaseModel):
    total: int
    eval_runs: list[EvalRunResponse]
