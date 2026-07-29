import { api } from "@/services/api";
import type {
  IntentCheckRequest,
  IntentCheckResponse,
  PlannerRequest,
  PlannerResponse,
  PlanUpdateRequest,
} from "./types";

export class PlannerService {
  static async checkIntent(
    payload: IntentCheckRequest,
  ): Promise<IntentCheckResponse> {
    const response = await api.post<IntentCheckResponse>(
      "/planner/intent-check",
      payload,
    );

    return response.data;
  }

  static async updatePlan(
    planId: number,
    payload: PlanUpdateRequest,
  ): Promise<PlannerResponse> {
    const response = await api.patch<PlannerResponse>(
      `/planner/${planId}`,
      payload,
    );

    return response.data;
  }
  static async createPlan(payload: PlannerRequest): Promise<PlannerResponse> {
    const response = await api.post<PlannerResponse>("/planner", payload);

    console.log("RAW PLANNER API RESPONSE", response.data);

    return response.data;
  }

  static async approvePlan(planId: number): Promise<PlannerResponse> {
    const response = await api.post<PlannerResponse>(
      `/planner/${planId}/approve`,
    );

    return response.data;
  }
}
