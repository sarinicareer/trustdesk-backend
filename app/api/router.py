from fastapi import APIRouter
from app.features.orders.router import router as order_router
from app.features.tickets.router import router as ticket_router
from app.features.knowledge.router import router as knowledge_router
from app.features.ai_assistant.triage.router import router as triage_router
from app.features.ai_assistant.draft.router import router as draft_router
from app.features.approvals.router import router as approvals_router
from app.features.actions.router import router as actions_router
from app.features.ai_assistant.agent_run.router import router as agent_run_router
from app.auth.router import router as auth_router
from app.features.evaluations.router import router as evaluation_router
from app.features.customers.router import (
    router as customer_router,
    employee_router,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(customer_router)
api_router.include_router(employee_router)
api_router.include_router(order_router)
api_router.include_router(ticket_router)
api_router.include_router(knowledge_router)
api_router.include_router(triage_router)
api_router.include_router(draft_router)
api_router.include_router(approvals_router)
api_router.include_router(actions_router)
api_router.include_router(agent_run_router)
api_router.include_router(evaluation_router)