
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.features.evaluations.model import EvalCase, EvalRun


def get_all_eval_cases(db: Session):
    statement = select(EvalCase).order_by(EvalCase.case_id)
    return db.scalars(statement).all()


def get_eval_cases_by_ids(db: Session, case_ids: list[str]):
    statement = (
        select(EvalCase)
        .where(EvalCase.case_id.in_(case_ids))
        .order_by(EvalCase.case_id)
    )
    return db.scalars(statement).all()


def get_eval_case_by_id(db: Session, case_id: str):
    return db.get(EvalCase, case_id)


def create_eval_run(db: Session, eval_run: EvalRun):
    db.add(eval_run)
    db.commit()
    db.refresh(eval_run)
    return eval_run


def get_eval_run_by_id(db: Session, eval_run_id: str):
    return db.get(EvalRun, eval_run_id)


def get_eval_runs(
    db: Session,
    skip: int = 0,
    limit: int = 20,
):
    total_statement = select(func.count()).select_from(EvalRun)
    total = db.scalar(total_statement) or 0

    statement = (
        select(EvalRun)
        .order_by(desc(EvalRun.started_at))
        .offset(skip)
        .limit(limit)
    )

    eval_runs = db.scalars(statement).all()

    return total, eval_runs
