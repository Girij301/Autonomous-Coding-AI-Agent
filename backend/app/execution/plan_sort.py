from app.schemas.planner import PlanStep


class PlanDependencyError(Exception):
    """
    Raised when a plan's dependency graph is invalid
    (unknown reference, self-dependency, or a cycle).
    """


def topological_sort(plan: list[PlanStep]) -> list[PlanStep]:
    """
    Order plan steps so that every step appears after
    all the steps it depends on.

    Falls back to the original relative order among steps
    that have no dependency relationship to each other
    (stable sort), so plans without depends_on behave
    exactly as before.
    """

    by_number = {step.step: step for step in plan}

    for step in plan:
        for dep in step.depends_on:
            if dep not in by_number:
                raise PlanDependencyError(
                    f"Step {step.step} depends on unknown step {dep}."
                )
            if dep == step.step:
                raise PlanDependencyError(
                    f"Step {step.step} cannot depend on itself."
                )

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {step.step: WHITE for step in plan}
    ordered: list[PlanStep] = []

    def visit(step: PlanStep, path: list[int]) -> None:
        color[step.step] = GRAY

        for dep in step.depends_on:
            dep_step = by_number[dep]

            if color[dep] == GRAY:
                cycle = " -> ".join(str(n) for n in path + [dep])
                raise PlanDependencyError(
                    f"Dependency cycle detected: {cycle}"
                )

            if color[dep] == WHITE:
                visit(dep_step, path + [dep])

        color[step.step] = BLACK
        ordered.append(step)

    for step in plan:
        if color[step.step] == WHITE:
            visit(step, [step.step])

    return ordered