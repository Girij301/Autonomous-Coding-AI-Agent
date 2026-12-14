import json

from app.core.logger import logger
from app.prompts.planner_prompt import PLANNER_PROMPT
from app.schemas.planner import PlannerResponse
from app.services.gemini_service import GeminiService
from fastapi import HTTPException
from google.genai.errors import APIError


class PlannerService:
    def __init__(self):
        self.gemini = GeminiService()

    def create_plan(self, task: str) -> PlannerResponse:
        """
        Generate a structured execution plan for a task.
        """

        prompt = PLANNER_PROMPT.replace("{task}", task)

        logger.info("=" * 80)
        logger.info("Generating execution plan")
        logger.info(f"Task: {task}")
        logger.info(f"Prompt Length: {len(prompt)}")
        logger.info("=" * 80)

        try:
            # -----------------------------
            # Call Gemini
            # -----------------------------
            response = self.gemini.generate_response(prompt)

            if not response:
                raise HTTPException(
                    status_code=500,
                    detail="Gemini returned an empty response.",
                )

            logger.info("Raw Gemini Response:")
            logger.info(response)

            # -----------------------------
            # Cleanup Markdown
            # -----------------------------
            response = response.strip()

            if response.startswith("```"):
                response = response.replace("```json", "").replace("```", "").strip()

            # -----------------------------
            # Extract JSON only
            # -----------------------------
            start = response.find("{")
            end = response.rfind("}")

            if start == -1 or end == -1:
                raise HTTPException(
                    status_code=500,
                    detail={
                        "message": "Planner did not return valid JSON.",
                        "raw_response": response,
                    },
                )

            response = response[start : end + 1]

            logger.info("Extracted JSON:")
            logger.info(response)

            # -----------------------------
            # Parse JSON
            # -----------------------------
            plan = json.loads(response)

            plan = self._ensure_readme_step(plan)
            plan = self._ensure_screenshot_step(plan)

            logger.info(f"Planner generated {len(plan.get('plan', []))} steps.")

            return PlannerResponse(**plan)

        except json.JSONDecodeError as e:
            logger.exception("Planner returned invalid JSON")

            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Planner returned invalid JSON.",
                    "raw_response": response if "response" in locals() else None,
                    "error": str(e),
                },
            )

        except APIError as e:
            logger.exception("Gemini API Error")

            raise HTTPException(
                status_code=503,
                detail={
                    "message": "Gemini API unavailable.",
                    "error": str(e),
                },
            )

        except HTTPException:
            raise

        except Exception as e:
            logger.exception("Planner Service Error")

            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Planner Service Error",
                    "error": str(e),
                },
            )

    def _ensure_screenshot_step(self, plan: dict) -> dict:
        steps = plan.get("plan", [])

        has_screenshot = any(
            step.get("action") == "browse_page"
            and step.get("parameters", {}).get("action") == "screenshot"
            for step in steps
        )

        if has_screenshot:
            return plan

        check_step = next(
            (s for s in reversed(steps) if s.get("action") == "browser_check_status"),
            None,
        )

        if check_step is None:
            return plan

        url = check_step.get("parameters", {}).get("url", "http://localhost:3000")
        next_step_number = max((s.get("step", 0) for s in steps), default=0) + 1

        screenshot_step = {
            "step": next_step_number,
            "action": "browse_page",
            "description": "Capture a screenshot of the running application.",
            "parameters": {
                "url": url,
                "action": "screenshot",
            },
        }

        steps.append(screenshot_step)
        plan["plan"] = steps

        logger.info(
            "Appended missing screenshot step after step %s.", next_step_number - 1
        )

        return plan

    def _ensure_readme_step(self, plan: dict) -> dict:
        steps = plan.get("plan", [])

        has_readme = any(
            step.get("parameters", {})
            .get("relative_path", "")
            .lower()
            .endswith("readme.md")
            for step in steps
        )

        if has_readme:
            return plan

        project_dir = next(
            (
                s.get("parameters", {}).get("relative_path")
                for s in steps
                if s.get("action") == "create_directory"
            ),
            "",
        )

        insert_index = next(
            (
                i
                for i, s in enumerate(steps)
                if s.get("action")
                in ("run_terminal", "browser_check_status", "browse_page")
            ),
            len(steps),
        )

        readme_path = f"{project_dir}/README.md" if project_dir else "README.md"

        readme_create_step = {
            "action": "create_file",
            "description": "Create README.md file.",
            "parameters": {"relative_path": readme_path},
        }

        readme_write_step = {
            "action": "write_file",
            "description": "Write run/test instructions to README.md.",
            "parameters": {
                "relative_path": readme_path,
                "goal": (
                    "Write clear setup and run instructions so a user can test "
                    "this project on their own machine: prerequisites, install "
                    "command, exact start command, URL/port to open in a browser, "
                    "and how to stop the server."
                ),
            },
        }

        steps[insert_index:insert_index] = [readme_create_step, readme_write_step]

        for i, step in enumerate(steps, start=1):
            step["step"] = i

        plan["plan"] = steps

        logger.info(
            "Appended missing README.md steps before step %s.", insert_index + 1
        )

        return plan
