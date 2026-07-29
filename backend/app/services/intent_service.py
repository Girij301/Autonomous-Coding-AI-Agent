import json

from app.core.logger import logger
from app.prompts.intent_prompt import INTENT_CHECK_PROMPT
from app.schemas.intent import IntentCheckResponse
from app.services.gemini_service import GeminiService
from fastapi import HTTPException
from google.genai.errors import APIError


class IntentService:
    def __init__(self):
        self.gemini = GeminiService()

    def check(
        self,
        task: str,
        answers: dict[str, str] | None = None,
    ) -> IntentCheckResponse:

        answers_text = (
            json.dumps(answers, indent=2) if answers else "None provided."
        )

        prompt = INTENT_CHECK_PROMPT.replace("{task}", task).replace(
            "{answers}", answers_text
        )

        logger.info("=" * 80)
        logger.info("Running intent check")
        logger.info(f"Task: {task}")
        logger.info("=" * 80)

        try:
            response = self.gemini.generate_response(prompt)

            if not response:
                raise HTTPException(
                    status_code=500,
                    detail="Gemini returned an empty response.",
                )

            logger.info("Raw Intent Check Response:")
            logger.info(response)

            response = response.strip()

            if response.startswith("```"):
                response = response.replace("```json", "").replace("```", "").strip()

            start = response.find("{")
            end = response.rfind("}")

            if start == -1 or end == -1:
                raise HTTPException(
                    status_code=500,
                    detail={
                        "message": "Intent check did not return valid JSON.",
                        "raw_response": response,
                    },
                )

            response = response[start : end + 1]

            parsed = json.loads(response)

            return IntentCheckResponse(**parsed)

        except json.JSONDecodeError as e:
            logger.exception("Intent check returned invalid JSON")

            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Intent check returned invalid JSON.",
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
            logger.exception("Intent Service Error")

            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Intent Service Error",
                    "error": str(e),
                },
            )