
import json
from pathlib import Path

from sqlalchemy import select

from app.core.enums import RiskLevel
from app.database.session import SessionLocal
from app.features.actions.model import ToolActionCatalog


# Project structure:
# Trust-Desk/
#   data/tool_actions.json
#   trustdesk-backend/
#       app/features/actions/seed.py

PROJECT_ROOT = Path(__file__).resolve().parents[4]
SEED_FILE = PROJECT_ROOT / "data" / "tool_actions.json"


def seed_tool_action_catalog():
    if not SEED_FILE.exists():
        raise FileNotFoundError(
            f"Tool actions JSON file not found: {SEED_FILE}"
        )

    with SEED_FILE.open("r", encoding="utf-8") as file:
        tool_definitions = json.load(file)

    db = SessionLocal()

    try:
        inserted_count = 0
        updated_count = 0

        for definition in tool_definitions:
            tool_name = definition["tool_name"]

            statement = select(ToolActionCatalog).where(
                ToolActionCatalog.tool_name == tool_name
            )

            existing_tool = db.scalars(statement).first()

            # Store additional configuration in metadata_json.
            known_fields = {
                "tool_name",
                "description",
                "risk_level",
                "requires_human_approval",
                "allowed_categories",
                "required_fields",
            }

            metadata = {
                key: value
                for key, value in definition.items()
                if key not in known_fields
            }

            # Convert the string into the corresponding enum.
            risk_level = RiskLevel(definition["risk_level"])

            if existing_tool:
                # Update existing catalog entry.
                existing_tool.description = definition["description"]
                existing_tool.risk_level = risk_level
                existing_tool.requires_human_approval = (
                    definition["requires_human_approval"]
                )
                existing_tool.allowed_categories = (
                    definition["allowed_categories"]
                )
                existing_tool.required_fields = (
                    definition["required_fields"]
                )
                existing_tool.metadata_json = metadata

                updated_count += 1

            else:
                # Insert a new catalog entry.
                new_tool = ToolActionCatalog(
                    tool_id=f"tool_{tool_name}",
                    tool_name=tool_name,
                    description=definition["description"],
                    risk_level=risk_level,
                    requires_human_approval=(
                        definition["requires_human_approval"]
                    ),
                    allowed_categories=definition["allowed_categories"],
                    required_fields=definition["required_fields"],
                    metadata_json=metadata,
                )

                db.add(new_tool)
                inserted_count += 1

        db.commit()

        print("Tool Action Catalog seeding completed!")
        print(f"Inserted: {inserted_count}")
        print(f"Updated: {updated_count}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_tool_action_catalog()
