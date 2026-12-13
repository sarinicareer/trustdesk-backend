
import json
from pathlib import Path

from app.database.session import SessionLocal
from app.features.evaluations.model import EvalCase
from app.features.tickets.model import Ticket

def seed_eval_cases():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "eval_cases.jsonl"
    )

    if not file_path.exists():
        raise FileNotFoundError(
            f"Evaluation cases file not found: {file_path}"
        )

    db = SessionLocal()

    inserted = 0
    skipped = 0

    try:
        with file_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                case_data = json.loads(line)

                case_id = case_data["case_id"]

                existing_case = db.get(EvalCase, case_id)

                if existing_case:
                    print(f"Skipped: {case_id} already exists")
                    skipped += 1
                    continue

                eval_case = EvalCase(
                    case_id=case_id,
                    ticket_id=case_data.get("ticket_id"),
                    input=case_data["input"],
                    expected=case_data["expected"],
                )

                db.add(eval_case)
                inserted += 1

        db.commit()

        print("\nEvaluation case seeding completed!")
        print(f"Inserted: {inserted}")
        print(f"Skipped: {skipped}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_eval_cases()
