import { api } from "@/services/api";

import type {
  ExecuteRequest,
  ExecutionStartResponse,
  ExecutionHistoryItem,
  ExecutionStepItem,
} from "./types";

export class ExecutionService {
  static async execute(
    payload: ExecuteRequest,
  ): Promise<ExecutionStartResponse> {
    const { data } = await api.post<ExecutionStartResponse>(
      "/execute",
      payload,
    );

    return data;
  }

  static async getBySession(
    sessionId: string,
  ): Promise<ExecutionHistoryItem> {
    const { data } = await api.get<ExecutionHistoryItem>(
      `/executions/by-session/${sessionId}`,
    );

    return data;
  }

  static async list(): Promise<ExecutionHistoryItem[]> {
    const { data } = await api.get<ExecutionHistoryItem[]>(
      "/executions",
    );

    return data;
  }

  static async getSteps(
    executionId: number,
  ): Promise<ExecutionStepItem[]> {
    const { data } = await api.get<ExecutionStepItem[]>(
      `/executions/${executionId}/steps`,
    );

    return data;
  }
}