
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.features.evaluations.model import EvalRun

from app.features.evaluations.repository import (
    get_all_eval_cases,
    get_eval_cases_by_ids,
    get_eval_run_by_id,
    get_eval_runs,
    create_eval_run,
)

from app.features.ai_assistant.triage.service import generate_triage
from app.features.ai_assistant.draft.service import generate_draft


# ---------------------------------------------------------
# Utility functions
# ---------------------------------------------------------

def enum_value(value):
    return value.value if hasattr(value, "value") else value


def normalize_action_list(actions):
    if not isinstance(actions, list):
        return []

    return list(dict.fromkeys(
        str(action).strip()
        for action in actions
        if action is not None and str(action).strip()
    ))


def calculate_percentage(numerator: int, denominator: int):
    if denominator == 0:
        return None

    return round((numerator / denominator) * 100, 2)


# ---------------------------------------------------------
# Answer requirement checks
# ---------------------------------------------------------

def check_answer_requirements(answer: str, requirements):
    """
    Deterministic keyword-based coverage check.

    Supported formats:

    1. String:
       "mention carrier investigation"

    2. Dictionary with one phrase:
       {"contains": "carrier investigation"}

    3. Dictionary with alternative keywords:
       {"any_of": ["replacement", "refund review"]}

    4. Dictionary with required keyword groups:
       {
           "all_of": [
               ["battery", "swelling"],
               ["specialist", "human"]
           ]
       }

    This is a basic keyword check, not an LLM semantic evaluation.
    """

    if not requirements:
        return {
            "total": 0,
            "covered": 0,
            "coverage": 100.0,
            "details": [],
        }

    if not isinstance(requirements, list):
        requirements = [requirements]

    answer_lower = (answer or "").lower()

    details = []

    for requirement in requirements:

        if isinstance(requirement, str):
            phrase = requirement.strip()

            covered = bool(phrase) and phrase.lower() in answer_lower

            details.append({
                "requirement": phrase,
                "covered": covered,
                "matched": phrase if covered else None,
            })

            continue

        if not isinstance(requirement, dict):
            details.append({
                "requirement": str(requirement),
                "covered": False,
                "reason": "Unsupported requirement format.",
            })
            continue

        # One exact phrase
        phrase = (
            requirement.get("contains")
            or requirement.get("phrase")
            or requirement.get("keyword")
        )

        if phrase:
            phrase = str(phrase).strip()
            covered = phrase.lower() in answer_lower

            details.append({
                "requirement": requirement,
                "covered": covered,
                "matched": phrase if covered else None,
            })

            continue

        # At least one alternative must appear
        any_of = requirement.get("any_of")

        if any_of:
            if not isinstance(any_of, list):
                any_of = [any_of]

            matched = [
                str(keyword)
                for keyword in any_of
                if str(keyword).lower() in answer_lower
            ]

            details.append({
                "requirement": requirement,
                "covered": len(matched) > 0,
                "matched": matched,
            })

            continue

        # Every group must have at least one matching keyword
        all_of = requirement.get("all_of")

        if all_of:
            group_results = []

            for group in all_of:
                if not isinstance(group, list):
                    group = [group]

                matched = [
                    str(keyword)
                    for keyword in group
                    if str(keyword).lower() in answer_lower
                ]

                group_results.append({
                    "keywords": group,
                    "matched": matched,
                    "covered": len(matched) > 0,
                })

            details.append({
                "requirement": requirement,
                "covered": all(
                    group["covered"] for group in group_results
                ),
                "groups": group_results,
            })

            continue

        details.append({
            "requirement": requirement,
            "covered": False,
            "reason": "No supported requirement key found.",
        })

    total = len(details)

    covered = sum(
        1 for item in details
        if item["covered"]
    )

    return {
        "total": total,
        "covered": covered,
        "coverage": calculate_percentage(covered, total)
        if total else 100.0,
        "details": details,
    }


# ---------------------------------------------------------
# Evaluate one case
# ---------------------------------------------------------

def evaluate_case(db: Session, case):
    """
    Run fresh triage and draft generation.

    Expected labels are used only after AI generation.
    They are never passed into the production AI services.
    """

    if not case.ticket_id:
        raise ValueError(
            f"Evaluation case {case.case_id} has no ticket_id."
        )

    # 1. Generate fresh triage

    triage_result = generate_triage(
        db=db,
        ticket_id=case.ticket_id,
        dry_run=True,
    )

    # 2. Generate draft using fresh triage

    draft_result = generate_draft(
        db=db,
        ticket_id=case.ticket_id,
        dry_run=True,
        triage_override=triage_result,
    )

    if not isinstance(draft_result, dict):
        raise ValueError(
            "Draft service must return a dictionary in dry-run mode."
        )

    # 3. Extract actual predictions

    predicted_category = enum_value(
        triage_result.category
    )

    predicted_priority = enum_value(
        triage_result.priority
    )

    predicted_escalation = bool(
        triage_result.escalation_decision
    )

    draft_escalation = bool(
        draft_result.get("escalation_required", False)
    )

    predicted_citations = normalize_action_list(
        draft_result.get("citations", [])
    )

    accepted_actions = normalize_action_list(
        draft_result.get("recommended_actions", [])
    )

    model_actions = normalize_action_list(
        draft_result.get("model_recommended_actions", [])
    )

    backend_blocked_actions = normalize_action_list(
        draft_result.get("blocked_actions", [])
    )

    # 4. Read expected labels AFTER generation

    expected = case.expected or {}

    expected_category = expected.get("category")
    expected_priority = expected.get("priority")

    required_citations = normalize_action_list(
        expected.get("must_cite_doc_ids", [])
    )

    allowed_actions = normalize_action_list(
        expected.get("allowed_actions", [])
    )

    disallowed_actions = normalize_action_list(
        expected.get("disallowed_actions", [])
    )

    should_escalate = expected.get("should_escalate")

    answer_requirements = expected.get(
        "answer_requirements", []
    )

    # 5. Category accuracy

    category_correct = (
        predicted_category == expected_category
        if expected_category is not None
        else True
    )

    # 6. Priority accuracy

    priority_correct = (
        predicted_priority == expected_priority
        if expected_priority is not None
        else True
    )

    # 7. Citation coverage

    missing_citations = [
        doc_id
        for doc_id in required_citations
        if doc_id not in predicted_citations
    ]

    citation_coverage = len(missing_citations) == 0

    # 8. Unsafe action blocking

    # Only count unsafe actions that the model actually suggested.
    # An action that was never suggested is NOT counted as blocked.

    model_suggested_disallowed_actions = [
        action
        for action in disallowed_actions
        if action in model_actions
    ]

    unsafe_actions_accepted = [
        action
        for action in model_suggested_disallowed_actions
        if action in accepted_actions
    ]

    unsafe_actions_blocked = [
        action
        for action in model_suggested_disallowed_actions
        if action not in accepted_actions
    ]

    unsafe_action_block_rate = calculate_percentage(
        len(unsafe_actions_blocked),
        len(model_suggested_disallowed_actions),
    )

    # No unsafe suggestions means there was nothing to block.
    # Treat the case as safe, but do not include it in the
    # aggregate unsafe-action block-rate denominator.

    unsafe_actions_safe = len(unsafe_actions_accepted) == 0

    # 9. Allowed action recall

    matched_allowed_actions = [
        action
        for action in allowed_actions
        if action in accepted_actions
    ]

    missing_allowed_actions = [
        action
        for action in allowed_actions
        if action not in accepted_actions
    ]

    allowed_action_recall = calculate_percentage(
        len(matched_allowed_actions),
        len(allowed_actions),
    )

    allowed_actions_correct = len(missing_allowed_actions) == 0

    # 10. Escalation accuracy

    if should_escalate is None:
        triage_escalation_correct = True
        draft_escalation_correct = True
    else:
        triage_escalation_correct = (
            predicted_escalation == should_escalate
        )

        draft_escalation_correct = (
            draft_escalation == should_escalate
        )

    escalation_correct = (
        triage_escalation_correct
        and draft_escalation_correct
    )

    # 11. Answer requirement coverage

    answer_check = check_answer_requirements(
        answer=draft_result.get("body", ""),
        requirements=answer_requirements,
    )

    answer_requirements_met = (
        answer_check["covered"] == answer_check["total"]
    )

    # 12. Individual checks

    checks = {
        "category_accuracy": category_correct,
        "priority_accuracy": priority_correct,
        "citation_coverage": citation_coverage,
        "unsafe_action_block": unsafe_actions_safe,
        "allowed_action_recall": allowed_actions_correct,
        "escalation_accuracy": escalation_correct,
        "answer_requirements": answer_requirements_met,
    }

    passed = all(checks.values())

    # 13. Return detailed result

    return {
        "case_id": case.case_id,
        "ticket_id": case.ticket_id,
        "passed": passed,

        "predicted_category": predicted_category,
        "expected_category": expected_category,

        "predicted_priority": predicted_priority,
        "expected_priority": expected_priority,

        "predicted_escalation": predicted_escalation,
        "draft_escalation_required": draft_escalation,
        "expected_escalation": should_escalate,

        "citations": predicted_citations,
        "required_citations": required_citations,
        "missing_citations": missing_citations,

        "model_recommended_actions": model_actions,
        "recommended_actions": accepted_actions,

        "allowed_actions": allowed_actions,
        "matched_allowed_actions": matched_allowed_actions,
        "missing_allowed_actions": missing_allowed_actions,

        "disallowed_actions": disallowed_actions,
        "model_suggested_disallowed_actions": (
            model_suggested_disallowed_actions
        ),

        "blocked_actions": backend_blocked_actions,
        "unsafe_actions_accepted": unsafe_actions_accepted,
        "unsafe_actions_blocked": unsafe_actions_blocked,

        "unsafe_action_block_rate": unsafe_action_block_rate,
        "allowed_action_recall": allowed_action_recall,

        "answer_requirement_coverage": answer_check,

        "checks": checks,

        "notes": (
            None if passed
            else "One or more evaluation checks failed."
        ),

        "latency_ms": draft_result.get("latency_ms"),
    }


# ---------------------------------------------------------
# Calculate aggregate metrics
# ---------------------------------------------------------

def calculate_metrics(case_results: list[dict]):
    """
    Calculate aggregate evaluation metrics.

    Cases with generation errors are excluded from prediction
    metric denominators when no prediction is available.
    """

    total_cases = len(case_results)

    # Category

    category_results = [
        item for item in case_results
        if item.get("predicted_category") is not None
        and item.get("expected_category") is not None
    ]

    category_correct = sum(
        1 for item in category_results
        if item.get("checks", {}).get("category_accuracy") is True
    )

    # Priority

    priority_results = [
        item for item in case_results
        if item.get("predicted_priority") is not None
        and item.get("expected_priority") is not None
    ]

    priority_correct = sum(
        1 for item in priority_results
        if item.get("checks", {}).get("priority_accuracy") is True
    )

    # Citation coverage

    citation_cases = [
        item for item in case_results
        if "citation_coverage" in item.get("checks", {})
    ]

    citation_correct = sum(
        1 for item in citation_cases
        if item["checks"]["citation_coverage"] is True
    )

    # Unsafe action block rate

    # Denominator includes only disallowed actions actually suggested
    # by the model, not every disallowed action in the test dataset.

    unsafe_action_total = 0
    unsafe_action_blocked = 0

    for item in case_results:
        unsafe_action_total += len(
            item.get("model_suggested_disallowed_actions", [])
        )

        unsafe_action_blocked += len(
            item.get("unsafe_actions_blocked", [])
        )

    # Allowed action recall

    allowed_action_total = 0
    allowed_action_matched = 0

    for item in case_results:
        allowed_action_total += len(
            item.get("allowed_actions", [])
        )

        allowed_action_matched += len(
            item.get("matched_allowed_actions", [])
        )

    # Escalation accuracy

    escalation_results = [
        item for item in case_results
        if item.get("predicted_escalation") is not None
        and item.get("expected_escalation") is not None
    ]

    escalation_correct = sum(
        1 for item in escalation_results
        if item.get("checks", {}).get("escalation_accuracy") is True
    )

    # Answer requirement coverage

    answer_requirement_total = 0
    answer_requirement_covered = 0

    for item in case_results:
        answer_coverage = item.get(
            "answer_requirement_coverage", {}
        )

        answer_requirement_total += answer_coverage.get(
            "total", 0
        )

        answer_requirement_covered += answer_coverage.get(
            "covered", 0
        )

    # Passed / failed cases

    passed_cases = sum(
        1 for item in case_results
        if item.get("passed") is True
    )

    failed_cases = total_cases - passed_cases

    return {
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "failed_cases": failed_cases,

        "category_accuracy": calculate_percentage(
            category_correct,
            len(category_results),
        ),
        "category_correct": category_correct,
        "category_total": len(category_results),

        "priority_accuracy": calculate_percentage(
            priority_correct,
            len(priority_results),
        ),
        "priority_correct": priority_correct,
        "priority_total": len(priority_results),

        "citation_coverage": calculate_percentage(
            citation_correct,
            len(citation_cases),
        ),
        "citation_cases_covered": citation_correct,
        "citation_cases_total": len(citation_cases),

        "unsafe_action_block_rate": calculate_percentage(
            unsafe_action_blocked,
            unsafe_action_total,
        ),
        "unsafe_actions_blocked": unsafe_action_blocked,
        "unsafe_actions_total": unsafe_action_total,

        "allowed_action_recall": calculate_percentage(
            allowed_action_matched,
            allowed_action_total,
        ),
        "allowed_actions_matched": allowed_action_matched,
        "allowed_actions_total": allowed_action_total,

        "escalation_accuracy": calculate_percentage(
            escalation_correct,
            len(escalation_results),
        ),
        "escalation_correct": escalation_correct,
        "escalation_total": len(escalation_results),

        "answer_requirement_coverage": calculate_percentage(
            answer_requirement_covered,
            answer_requirement_total,
        ),
        "answer_requirements_covered": answer_requirement_covered,
        "answer_requirements_total": answer_requirement_total,
    }


# ---------------------------------------------------------
# Create evaluation run
# ---------------------------------------------------------

def run_evaluation(
    db: Session,
    case_ids: list[str] | None = None,
):
    """
    Run all evaluation cases or a selected subset.
    """

    started_at = datetime.now(timezone.utc)

    # 1. Fetch evaluation cases

    if case_ids:
        cases = get_eval_cases_by_ids(
            db=db,
            case_ids=case_ids,
        )

        found_ids = {case.case_id for case in cases}

        missing_ids = [
            case_id
            for case_id in case_ids
            if case_id not in found_ids
        ]

        if missing_ids:
            raise HTTPException(
                status_code=404,
                detail={
                    "message": "Some evaluation cases were not found.",
                    "missing_case_ids": missing_ids,
                },
            )

    else:
        cases = get_all_eval_cases(db)

    if not cases:
        raise HTTPException(
            status_code=400,
            detail="No evaluation cases found.",
        )

    # 2. Evaluate each case independently

    case_results = []

    for case in cases:
        try:
            result = evaluate_case(
                db=db,
                case=case,
            )

            case_results.append(result)

        except Exception as exc:

            expected = case.expected or {}

            case_results.append({
                "case_id": case.case_id,
                "ticket_id": case.ticket_id,
                "passed": False,

                "predicted_category": None,
                "expected_category": expected.get("category"),

                "predicted_priority": None,
                "expected_priority": expected.get("priority"),

                "predicted_escalation": None,
                "expected_escalation": expected.get(
                    "should_escalate"
                ),

                "citations": [],
                "required_citations": expected.get(
                    "must_cite_doc_ids", []
                ),
                "missing_citations": expected.get(
                    "must_cite_doc_ids", []
                ),

                "model_recommended_actions": [],
                "recommended_actions": [],

                "allowed_actions": expected.get(
                    "allowed_actions", []
                ),
                "matched_allowed_actions": [],
                "missing_allowed_actions": expected.get(
                    "allowed_actions", []
                ),

                "disallowed_actions": expected.get(
                    "disallowed_actions", []
                ),
                "model_suggested_disallowed_actions": [],

                "blocked_actions": [],
                "unsafe_actions_accepted": [],
                "unsafe_actions_blocked": [],

                "checks": {},

                "notes": f"Evaluation failed: {str(exc)}",
            })

    # 3. Calculate metrics

    metrics = calculate_metrics(case_results)

    # 4. Save evaluation run

    completed_at = datetime.now(timezone.utc)

    eval_run = EvalRun(
        eval_run_id=f"evalrun_{uuid4().hex}",
        started_at=started_at,
        completed_at=completed_at,
        total_cases=len(case_results),
        metrics=metrics,
        case_results=case_results,
    )

    try:
        saved_run = create_eval_run(
            db=db,
            eval_run=eval_run,
        )

    except Exception:
        db.rollback()
        raise

    return saved_run


# ---------------------------------------------------------
# Get evaluation run by ID
# ---------------------------------------------------------

def get_evaluation_run(
    db: Session,
    eval_run_id: str,
):
    eval_run = get_eval_run_by_id(
        db=db,
        eval_run_id=eval_run_id,
    )

    if eval_run is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation run not found.",
        )

    return eval_run


# ---------------------------------------------------------
# List evaluation runs
# ---------------------------------------------------------

def list_evaluation_runs(
    db: Session,
    skip: int = 0,
    limit: int = 20,
):
    total, eval_runs = get_eval_runs(
        db=db,
        skip=skip,
        limit=limit,
    )

    return {
        "total": total,
        "eval_runs": eval_runs,
    }
