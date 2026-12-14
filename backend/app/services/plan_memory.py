import json
import time

from app.core.database import SessionLocal
from app.core.logger import logger
from app.models.plan import Plan
from sqlalchemy.exc import OperationalError


def save_plan(
    session_id: str,
    user_task: str,
    plan: dict,
) -> Plan:

    max_retries = 3
    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):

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

        except OperationalError as e:

            db.rollback()

            last_error = e

            logger.warning(
                f"Database connection error on attempt "
                f"{attempt}/{max_retries}: {str(e)}"
            )

            if attempt < max_retries:
                wait_time = 2 * attempt
                logger.info(f"Retrying save_plan in {wait_time} seconds...")
                time.sleep(wait_time)
                continue

            logger.exception(f"Database Error after {max_retries} attempts: {str(e)}")
            raise

        except Exception as e:

            db.rollback()

            logger.exception(f"Database Error: {str(e)}")

            raise

        finally:

            db.close()

    # Should never reach here, but guards against silent fall-through
    raise last_error
