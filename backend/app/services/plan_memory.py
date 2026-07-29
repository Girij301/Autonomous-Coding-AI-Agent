import json

from app.core.database import SessionLocal
from app.core.logger import logger
from app.models.plan import Plan


def save_plan(
    session_id: str,
    user_task: str,
    plan: dict,
) -> Plan:

    db = SessionLocal()

    try:

        new_plan = Plan(
            session_id=session_id,
            user_task=user_task,
            plan=json.dumps(plan),
            status="draft",
            version=1,
        )

        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)

        logger.info("Plan saved successfully.")

        return new_plan

    except Exception as e:

        db.rollback()

        logger.exception(f"Database Error: {str(e)}")

        raise

    finally:

        db.close()
