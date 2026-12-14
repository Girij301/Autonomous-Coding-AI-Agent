export interface ChatRequest {
  session_id: string;
  message: string;
}

export interface ChatResponse {
  success: boolean;
  message: string;
  data: {
    response: string;
  };
  error: string | null;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  activeQuestion?: import("@/services/planner").ClarificationQuestion;
}

export interface ChatHistoryMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatHistoryResponse {
  success: boolean;
  message: string;
  data: {
    messages: ChatHistoryMessage[];
  };
  error: string | null;
}