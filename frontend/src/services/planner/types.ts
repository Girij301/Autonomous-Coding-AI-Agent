export interface PlannerRequest {
  session_id: string;
  task: string;
}

export type ActionType =
  | "create_directory"
  | "create_file"
  | "write_file"
  | "append_file"
  | "delete_file"
  | "read_file"
  | "list_directory"
  | "run_terminal";

export interface PlanStep {
  step: number;
  action: ActionType;
  description: string;
  depends_on: number[];
  parameters: Record<string, unknown>;
}

export type PlanStatus = "draft" | "approved" | "executing" | "completed";

export interface PlannerData {
  plan_id: number;
  session_id: string;
  task: string;
  plan: PlanStep[];
  status: PlanStatus;
  version: number;
}

export interface PlanUpdateRequest {
  plan: PlanStep[];
}

export interface PlannerResponse {
  success: boolean;
  message: string;
  data: PlannerData;
  error: string | null;
}

export interface ClarificationQuestion {
  id: string;
  question: string;
  options: string[] | null;
}

export interface IntentCheckRequest {
  session_id: string;
  task: string;
  answers?: Record<string, string>;
}

export interface IntentCheckData {
  status: "sufficient" | "needs_clarification";
  questions: ClarificationQuestion[];
  enriched_task: string | null;
}

export interface IntentCheckResponse {
  success: boolean;
  message: string;
  data: IntentCheckData;
  error: string | null;
}

export interface PlanBySessionResponse {
  success: boolean;
  message: string;
  data: PlannerData | null;
  error: string | null;
}