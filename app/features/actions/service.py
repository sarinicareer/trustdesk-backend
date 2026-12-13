from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import ApprovalDecision, ToolActionStatus
from app.features.actions.model import ToolActionCatalog, ToolActionRequest
from app.features.actions import repository
from app.features.approvals.model import Approval
from app.features.customers.model import Customer

def request_tool_action(
    db: Session,
    request_data,
    commit: bool = True,
):
    # 1. Check whether the ticket exists
    ticket = repository.get_ticket_by_id(
        db,
        request_data.ticket_id,
    )

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # 2. Check whether the tool exists in the catalog
    tool = repository.get_tool_by_name(
        db,
        request_data.tool_name,
    )

    if tool is None:
        raise HTTPException(
            status_code=404,
            detail="Tool action not found in catalog",
        )

    # 3. Check for an existing idempotency key
    existing_action = repository.get_action_by_idempotency_key(
        db,
        request_data.idempotency_key,
    )

    if existing_action:
        raise HTTPException(
            status_code=409,
            detail="An action with this idempotency key already exists",
        )

    # 4. Fetch the latest triage result
    triage = repository.get_latest_triage(
        db,
        request_data.ticket_id,
    )

    if triage is None:
        raise HTTPException(
            status_code=400,
            detail="Ticket must be triaged before requesting a tool action",
        )

    # 5. Validate tool against the ticket category
    ticket_category = triage.category.value

    if ticket_category not in tool.allowed_categories:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Tool '{tool.tool_name}' is not allowed "
                f"for ticket category '{ticket_category}'"
            ),
        )

    # 6. Validate customer ownership and identity verification
    if tool.tool_name in {"lock_account", "issue_coupon"}:
        customer_id = request_data.payload.get("customer_id")

        if customer_id != ticket.customer_id:
            raise HTTPException(
                status_code=403,
                detail="Customer ID does not match the ticket customer",
            )

    if tool.tool_name == "lock_account":
        customer = db.get(Customer, ticket.customer_id)

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found",
            )

        if customer.verified is not True:
            raise HTTPException(
                status_code=403,
                detail=(
                    "Identity verification is required "
                    "before making account changes"
                ),
            )

    # 7. Validate required payload fields
    required_fields = [
        field
        for field in tool.required_fields
        if field != "idempotency_key"
    ]

    missing_fields = [
        field
        for field in required_fields
        if (
            field not in request_data.payload
            or request_data.payload[field] is None
            or (
                isinstance(request_data.payload[field], str)
                and not request_data.payload[field].strip()
            )
        )
    ]

    if missing_fields:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Missing required payload fields",
                "missing_fields": missing_fields,
            },
        )

    # 8. Determine initial action status
    action_status = (
        ToolActionStatus.APPROVAL_REQUIRED
        if tool.requires_human_approval
        else ToolActionStatus.REQUESTED
    )

    # 9. Create tool action request
    action = ToolActionRequest(
        action_id=f"action_{uuid4().hex}",
        ticket_id=request_data.ticket_id,
        tool_id=tool.tool_id,
        payload=request_data.payload,
        requires_human_approval=tool.requires_human_approval,
        risk_level=tool.risk_level,
        status=action_status,
        idempotency_key=request_data.idempotency_key,
    )

    try:
        repository.create_tool_action_request(db, action)

        if commit:
            db.commit()
        else:
            db.flush()

        db.refresh(action)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An action with this idempotency key already exists",
        )

    except Exception:
        db.rollback()
        raise

    # 10. Return action details
    return {
        "action_id": action.action_id,
        "ticket_id": action.ticket_id,
        "tool_id": action.tool_id,
        "tool_name": tool.tool_name,
        "payload": action.payload,
        "requires_human_approval": action.requires_human_approval,
        "risk_level": action.risk_level,
        "status": action.status,
        "idempotency_key": action.idempotency_key,
        "created_at": action.created_at,
    }


def execute_tool_action(db: Session, action_id: str):
    try:
        # 1. Fetch the action
        action = db.get(ToolActionRequest, action_id)

        if action is None:
            raise HTTPException(
                status_code=404,
                detail="Tool action not found",
            )

        # 2. Prevent duplicate execution
        if action.status == ToolActionStatus.EXECUTED:
            raise HTTPException(
                status_code=409,
                detail="Tool action has already been executed",
            )

        # 3. Check approval
        if action.requires_human_approval:
            approval = db.scalars(
                select(Approval)
                .where(Approval.action_id == action_id)
                .order_by(Approval.created_at.desc())
                .limit(1)
            ).first()

            if (
                approval is None
                or approval.decision != ApprovalDecision.APPROVED
            ):
                raise HTTPException(
                    status_code=403,
                    detail="Tool action has not been approved",
                )

            if action.status != ToolActionStatus.APPROVED:
                raise HTTPException(
                    status_code=400,
                    detail="Tool action is not in approved status",
                )

        elif action.status != ToolActionStatus.REQUESTED:
            raise HTTPException(
                status_code=400,
                detail="Tool action is not ready for execution",
            )

        # 4. Fetch tool catalog entry
        tool = db.get(ToolActionCatalog, action.tool_id)

        if tool is None:
            raise HTTPException(
                status_code=404,
                detail="Tool action catalog entry not found",
            )

        payload = action.payload or {}

        # 5. Execute simulated business operations

        # -----------------------------------------
        # A. ISSUE COUPON
        # -----------------------------------------
        if tool.tool_name == "issue_coupon":
            amount = payload.get("amount")
            customer_id = payload.get("customer_id")
            reason = payload.get("reason")

            max_amount = (tool.metadata_json or {}).get(
                "max_amount_inr", 1000
            )

            if (
                isinstance(amount, bool)
                or not isinstance(amount, (int, float))
                or amount <= 0
                or amount > max_amount
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid coupon amount",
                )

            if not customer_id or not isinstance(customer_id, str):
                raise HTTPException(
                    status_code=400,
                    detail="Valid customer ID is required",
                )

            if not reason or not isinstance(reason, str):
                raise HTTPException(
                    status_code=400,
                    detail="Valid coupon reason is required",
                )

            execution_result = {
                "message": "Coupon issued successfully (simulated)",
                "coupon_reference": f"coupon_{uuid4().hex[:12]}",
                "customer_id": customer_id,
                "amount": amount,
                "currency": "INR",
                "reason": reason,
                "simulated": True,
            }

        # -----------------------------------------
        # B. CREATE REPLACEMENT ORDER
        # -----------------------------------------
        elif tool.tool_name == "create_replacement_order":
            order_id = payload.get("order_id")
            sku = payload.get("sku")
            reason = payload.get("reason")

            if not isinstance(order_id, str) or not order_id.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Valid order ID is required",
                )

            if not isinstance(sku, str) or not sku.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Valid SKU is required",
                )

            if not isinstance(reason, str) or not reason.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Replacement reason is required",
                )

            execution_result = {
                "message": "Replacement order created successfully (simulated)",
                "replacement_reference": f"replacement_{uuid4().hex[:12]}",
                "original_order_id": order_id,
                "sku": sku,
                "reason": reason,
                "status": "replacement_requested",
                "simulated": True,
            }

        # -----------------------------------------
        # C. START REFUND REVIEW
        # -----------------------------------------
        elif tool.tool_name == "start_refund_review":
            order_id = payload.get("order_id")
            reason = payload.get("reason")
            amount = payload.get("amount")

            if not isinstance(order_id, str) or not order_id.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Valid order ID is required",
                )

            if not isinstance(reason, str) or not reason.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Refund review reason is required",
                )

            if (
                isinstance(amount, bool)
                or not isinstance(amount, (int, float))
                or amount <= 0
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Valid refund amount is required",
                )

            execution_result = {
                "message": "Refund review started successfully (simulated)",
                "refund_review_reference": f"refund_review_{uuid4().hex[:12]}",
                "order_id": order_id,
                "amount": amount,
                "currency": "INR",
                "reason": reason,
                "status": "refund_under_review",
                "simulated": True,
            }

        # -----------------------------------------
        # D. UNSUPPORTED ACTION
        # -----------------------------------------
        else:
            raise HTTPException(
                status_code=501,
                detail=(
                    f"Execution handler not implemented "
                    f"for '{tool.tool_name}'"
                ),
            )

        # 6. Update action status
        action.status = ToolActionStatus.EXECUTED

        db.commit()
        db.refresh(action)

        # 7. Return execution details
        return {
            "action_id": action.action_id,
            "tool_name": tool.tool_name,
            "status": action.status,
            "execution_result": execution_result,
        }

    except Exception:
        db.rollback()
        raise

def get_all_tool_actions(db: Session):
    actions = repository.get_all_tool_action_requests(db)

    results = []

    for action in actions:
        tool = db.get(ToolActionCatalog, action.tool_id)

        results.append({
            "action_id": action.action_id,
            "ticket_id": action.ticket_id,
            "tool_id": action.tool_id,
            "tool_name": tool.tool_name if tool else None,
            "payload": action.payload,
            "requires_human_approval": action.requires_human_approval,
            "risk_level": action.risk_level,
            "status": action.status,
            "idempotency_key": action.idempotency_key,
            "created_at": action.created_at,
        })

    return {
        "total": len(results),
        "actions": results,
    }