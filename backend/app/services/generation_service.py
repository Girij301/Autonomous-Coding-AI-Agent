from app.core.logger import logger
from app.services.gemini_service import GeminiService

UI_EXTENSIONS = {".html", ".css", ".jsx", ".tsx", ".vue", ".svelte", ".scss"}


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

        is_ui_file = any(relative_path.endswith(ext) for ext in UI_EXTENSIONS)

        design_section = ""
        if is_ui_file:
            design_section = """
DESIGN QUALITY REQUIREMENTS (this file affects visual output):

- Follow the palette, typography, and layout concept defined in DESIGN.md
  (see related files above) exactly. Do not substitute your own defaults.
- Never use system-ui/-apple-system as the only font stack — import and
  apply the typefaces named in DESIGN.md.
- Never default to white background + pure black text + one generic
  blue accent (#0d6efd or similar) unless DESIGN.md explicitly calls
  for that palette.
- Avoid uniform rounded-corner cards with flat drop shadows as the
  default component style unless DESIGN.md specifies it — vary spacing,
  hierarchy, and treatment intentionally.
- Include at least one deliberate interaction/motion detail (hover
  state, transition, scroll behavior) appropriate to the component.
- Match the layout concept and signature element named in DESIGN.md.
- If this project's globals.css does NOT contain "@tailwind base;", do NOT
  use Tailwind utility classes (e.g. bg-[#...], flex, px-8, hover:). Write
  plain CSS classes in globals.css instead and reference them via
  className="your-class-name".
- When using Tailwind utility classes for colors, ALWAYS use arbitrary
  value syntax with the exact hex from DESIGN.md, e.g. bg-[#0A0A0A],
  text-[#F5F5F5], border-[#C5A059]. NEVER invent named color classes
  like bg-obsidian, text-bone, or bg-slate — Tailwind does not recognize
  custom color names unless explicitly registered in tailwind.config.js,
  which this project does not do.
- If this file is a Next.js App Router component (page.tsx, layout.tsx, or
  any file under app/) and uses any interactivity — onClick, onSubmit,
  onChange, useState, useEffect, or any other event handler or React hook —
  it MUST start with 'use client'; as the very first line, before any
  imports. The App Router defaults every component to a Server Component,
  which cannot use event handlers or hooks.
"""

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
{design_section}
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
            temperature=0.6 if is_ui_file else 0.05,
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
