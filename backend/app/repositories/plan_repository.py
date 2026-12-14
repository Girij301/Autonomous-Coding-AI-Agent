import json

from app.models.plan import Plan
from fastapi import HTTPException
from sqlalchemy.orm import Session


class PlanRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, plan_id: int) -> Plan | None:
        return self.db.query(Plan).filter(Plan.id == plan_id).first()

    def get_by_id_or_404(self, plan_id: int) -> Plan:
        plan = self.get_by_id(plan_id)

        if plan is None:
            raise HTTPException(
                status_code=404,
                detail=f"Plan {plan_id} not found.",
            )

        return plan

    def update_steps(self, plan_id: int, steps: list[dict]) -> Plan:
        """
        Replace a plan's steps after validating the
        dependency graph. Only draft plans are editable.
        Bumps the version on every successful update.
        """

        plan = self.get_by_id_or_404(plan_id)

        if plan.status not in ("draft", "failed"):
            raise HTTPException(
                status_code=400,
                detail=f"Plan {plan_id} is '{plan.status}' and cannot be edited. "
                "Only draft or failed plans can be edited.",
            )

        self._validate_dependency_graph(steps)

        plan.plan = json.dumps({"task": plan.user_task, "plan": steps})
        plan.version += 1

        self.db.commit()
        self.db.refresh(plan)

        return plan

    def get_by_session(self, session_id: str) -> Plan | None:
        return (
            self.db.query(Plan)
            .filter(Plan.session_id == session_id)
            .order_by(Plan.id.desc())
            .first()
        )

    def approve(self, plan_id: int) -> Plan:
        plan = self.get_by_id_or_404(plan_id)

        if plan.status not in ("draft", "failed"):
            raise HTTPException(
                status_code=400,
                detail=f"Plan {plan_id} is '{plan.status}' and cannot be approved. "
                "Only draft or failed plans can be approved.",
            )

        plan.status = "approved"

        self.db.commit()
        self.db.refresh(plan)

        return plan

    def set_status(self, plan_id: int, status: str) -> Plan:

        plan = self.get_by_id_or_404(plan_id)

        plan.status = status

        self.db.commit()
        self.db.refresh(plan)

        return plan

    @staticmethod
    def _validate_dependency_graph(steps: list[dict]) -> None:

        step_numbers = {step["step"] for step in steps}

        for step in steps:
            for dep in step.get("depends_on", []):
                if dep not in step_numbers:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Step {step['step']} depends on unknown step {dep}.",
                    )
                if dep == step["step"]:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Step {step['step']} cannot depend on itself.",
                    )

        adjacency = {step["step"]: step.get("depends_on", []) for step in steps}

        WHITE, GRAY, BLACK = 0, 1, 2
        color = {step_num: WHITE for step_num in adjacency}

        def visit(node: int, path: list[int]) -> None:
            color[node] = GRAY

            for dep in adjacency[node]:
                if color[dep] == GRAY:
                    cycle = " -> ".join(str(n) for n in path + [dep])
                    raise HTTPException(
                        status_code=400,
                        detail=f"Dependency cycle detected: {cycle}",
                    )
                if color[dep] == WHITE:
                    visit(dep, path + [dep])

            color[node] = BLACK

        for step_num in adjacency:
            if color[step_num] == WHITE:
                visit(step_num, [step_num])
