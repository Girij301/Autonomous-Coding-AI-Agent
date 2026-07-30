from app.core.logger import logger
from app.services.gemini_service import GeminiService


class CodeGenerationService:
    """
    Generates the complete contents of a single file
    during autonomous execution.
    """

    def __init__(self):
        self.gemini = GeminiService()

    def generate(
        self,
        goal: str,
        step_description: str,
        relative_path: str,
        project_files: list[str] | None = None,
        related_files_content: dict[str, str] | None = None,
    ) -> str:
        """
        Generate the complete contents of a single file.

        Args:
            goal: Overall project goal.
            step_description: Description of the current planner step.
            relative_path: File to generate.
            project_files: Filenames of all files already created/planned
                           in this execution, so the model can reference
                           correct paths/names when linking.
            related_files_content: Full content of key sibling files
                           (e.g. package.json, other components) so the
                           model stays consistent with existing exports,
                           IDs, and class names.
        """

        file_list_section = ""
        if project_files:
            file_list_section = (
                "\nOther files in this project (use these EXACT paths/names "
                "when importing, linking scripts, or referencing IDs/classes "
                "— do not invent different names):\n"
                + "\n".join(f"- {f}" for f in project_files)
                + "\n"
            )

        related_content_section = ""
        if related_files_content:
            blocks = []
            for path, content in related_files_content.items():
                truncated = content[:3000]
                blocks.append(f"--- {path} ---\n{truncated}")
            related_content_section = (
                "\nContent of related files (stay consistent with these — "
                "matching exported names, element IDs, class names, and "
                "function signatures):\n" + "\n\n".join(blocks) + "\n"
            )

        prompt = f"""
You are an autonomous senior software engineer.

You are executing ONE step of an autonomous software development pipeline.

Overall Project Goal:

{goal}

Current Execution Step:

{step_description}

Target File:

{relative_path}
{file_list_section}{related_content_section}
Your responsibility is to generate ONLY the contents of the target file.

Important Rules:

- Generate only the requested file.
- Do NOT generate any other files.
- Do NOT explain your work.
- Do NOT describe your reasoning.
- Do NOT write tutorials.
- Do NOT include markdown.
- Do NOT include triple backticks.
- Do NOT include comments outside the source code.
- Return the COMPLETE file.
- The output will be written directly to disk.
- Keep the implementation concise and production-ready.
- If this file references other files (script src, CSS href, imports,
  API routes), the paths/names MUST exactly match the "Other files in
  this project" list above.
- If the target file is README.md, generate only a short project README
  suitable for the current execution step instead of a full
  documentation guide.

Return ONLY the file contents.
"""

        content = self.gemini.generate_response(
            prompt,
            temperature=0.05,
            max_output_tokens=2048,
        )

        if not content or not content.strip():
            logger.error(
                "Generation service returned empty content for %s",
                relative_path,
            )
            raise ValueError(
                f"AI generation returned empty content for '{relative_path}'."
            )

        return content