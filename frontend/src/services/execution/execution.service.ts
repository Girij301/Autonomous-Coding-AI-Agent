import { api } from "@/services/api";

import type {
  ExecuteRequest,
  ExecutionStartResponse,
  ExecutionHistoryItem,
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
}