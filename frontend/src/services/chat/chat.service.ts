import { api } from "@/services/api";

import type {
  ChatRequest,
  ChatResponse,
  ChatHistoryResponse,
  ChatHistoryMessage,
} from "./types";

export class ChatService {
  static async sendMessage(
    payload: ChatRequest
  ): Promise<ChatResponse> {
    const { data } =
      await api.post<ChatResponse>(
        "/chat",
        payload
      );

    return data;
  }

  static async getHistory(sessionId: string): Promise<ChatHistoryMessage[]> {
    const { data } = await api.get<ChatHistoryResponse>(
      `/chat/${sessionId}`,
    );

    return data.data.messages;
  }
}