import { useState } from "react";

import {
  PlannerService,
  type PlanStatus,
  type PlanStep,
} from "@/services/planner";

export function usePlanner() {
  const [plan, setPlan] = useState<PlanStep[]>([]);
  const [planId, setPlanId] = useState<number | null>(null);
  const [status, setStatus] = useState<PlanStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [approving, setApproving] = useState(false);
  const [saving, setSaving] = useState(false);

  async function createPlan(
    sessionId: string,
    task: string,
  ) {
    setLoading(true);

    try {
      const response =
        await PlannerService.createPlan({
          session_id: sessionId,
          task,
        });

      console.group("Planner Response");
      console.log("Full Response:", response);
      console.log("Plan Length:", response.data.plan.length);
      console.table(response.data.plan);
      console.groupEnd();

      setPlan(response.data.plan);
      setPlanId(response.data.plan_id);
      setStatus(response.data.status);
    } catch (error) {
      console.error("Planner Error:", error);

      setPlan([]);
      setPlanId(null);
      setStatus(null);
    } finally {
      setLoading(false);
    }
  }

  async function hydrate(sessionId: string) {
    try {
      const record = await PlannerService.getBySession(sessionId);

      if (record) {
        setPlan(record.plan);
        setPlanId(record.plan_id);
        setStatus(record.status);
      } else {
        setPlan([]);
        setPlanId(null);
        setStatus(null);
      }
    } catch (error) {
      console.error("Failed to load plan:", error);

      setPlan([]);
      setPlanId(null);
      setStatus(null);
    }
  }

  async function approvePlan() {
    if (planId === null) {
      return;
    }

    setApproving(true);

    try {
      const response = await PlannerService.approvePlan(planId);

      setPlan(response.data.plan);
      setStatus(response.data.status);
    } catch (error) {
      console.error("Plan Approval Error:", error);
    } finally {
      setApproving(false);
    }
  }

  async function updatePlan(steps: PlanStep[]) {
    if (planId === null) {
      return false;
    }

    setSaving(true);

    try {
      const response = await PlannerService.updatePlan(planId, {
        plan: steps,
      });

      setPlan(response.data.plan);
      setStatus(response.data.status);

      return true;
    } catch (error) {
      console.error("Plan Update Error:", error);

      return false;
    } finally {
      setSaving(false);
    }
  }

  return {
    plan,
    planId,
    status,
    loading,
    approving,
    saving,
    createPlan,
    approvePlan,
    updatePlan,
    hydrate,
  };
}