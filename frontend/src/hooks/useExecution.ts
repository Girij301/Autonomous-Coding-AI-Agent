import { useEffect } from "react";

import {
  ExecutionService,
  ExecutionWebSocketService,
  type ExecutionEvent,
} from "@/services/execution";

import { useExecutionStore, useWorkspaceStore } from "@/store";

// Module-level singleton: survives component remounts,
// unlike a per-hook-instance useRef. Only one physical
// websocket connection exists for the whole app.
let activeWebsocket: ExecutionWebSocketService | null = null;
let activeSessionId: string | null = null;

export function useExecution() {
  const { state, dispatch, reset, setConnected, setError, setExecution, setState } =
    useExecutionStore();

  const { refreshExplorer } = useWorkspaceStore();

  // No cleanup-on-unmount here anymore — the connection
  // is intentionally decoupled from any single component's
  // lifecycle. It closes itself on execution_finished or
  // on reconnect exhaustion, not on unmount.
  useEffect(() => {}, []);

  function connect(sessionId: string) {
    if (activeWebsocket && activeSessionId === sessionId) {
      return;
    }

    if (activeWebsocket) {
      activeWebsocket.disconnect();
      activeWebsocket = null;
    }

    const websocket = new ExecutionWebSocketService(sessionId);

    websocket.connect(
      (event: ExecutionEvent) => {
        console.log(
          "EVENT TYPE:",
          event.type,
          "EXECUTION:",
          event.execution_id,
        );

        dispatch(event);

        if (event.type === "execution_finished") {
          refreshExplorer();

          websocket.disconnect();

          activeWebsocket = null;
          activeSessionId = null;

          setConnected(false);
        }
      },

      () => {
        setConnected(true);
      },

      () => {
        setConnected(false);

        if (activeWebsocket === websocket) {
          activeWebsocket = null;
          activeSessionId = null;
        }
      },

      () => {
        setConnected(false);
        setError("WebSocket connection failed.");
      },

      async () => {
        try {
          const result = await ExecutionService.getBySession(sessionId);

          if (result.status === "SUCCESS" || result.status === "FAILED") {
            const fallbackEvent: ExecutionEvent = {
              type: "execution_finished",
              timestamp: result.completed_at ?? new Date().toISOString(),
              session_id: result.session_id,
              step_number: null,
              execution_id: result.id,
              message: "Execution completed.",
              payload: {
                success: result.status === "SUCCESS",
                execution: {
                  execution_id: result.id,
                  session_id: result.session_id,
                  plan_id: result.plan_id,
                  status: result.status,
                  workspace: result.workspace ?? "",
                  total_steps: result.total_steps,
                  successful_steps: result.successful_steps,
                  failed_steps: result.failed_steps,
                  retry_count: result.retry_count,
                  debug_count: result.debug_count,
                  validation_count: result.validation_count,
                  duration_ms: result.duration_ms,
                  started_at: result.started_at,
                  completed_at: result.completed_at,
                },
              },
            };

            dispatch(fallbackEvent);
            refreshExplorer();
          } else {
            setError("Lost connection to the execution. Please refresh.");
          }
        } catch {
          setError("Lost connection to the execution. Please refresh.");
        } finally {
          activeWebsocket = null;
          activeSessionId = null;
          setConnected(false);
        }
      },
    );

    activeWebsocket = websocket;
    activeSessionId = sessionId;
  }

  async function execute(
    sessionId: string,
    planId: number,
    onStarted?: () => void,
  ) {
    if (state.loading) {
      return;
    }

    reset();

    connect(sessionId);

    onStarted?.();

    setError(null);

    try {
      await ExecutionService.execute({
        session_id: sessionId,
        plan_id: planId,
      });
    } catch (error) {
      console.error(error);

      setError("Failed to execute the plan.");
    }
  }

  async function hydrate(sessionId: string) {
    try {
      const result = await ExecutionService.getBySession(sessionId);

      const steps = await ExecutionService.getSteps(result.id);

      setState({
        ...state,
        loading: result.status === "RUNNING" || result.status === "PENDING",
        execution: {
          execution_id: result.id,
          session_id: result.session_id,
          plan_id: result.plan_id,
          status: result.status,
          workspace: result.workspace ?? "",
          total_steps: result.total_steps,
          successful_steps: result.successful_steps,
          failed_steps: result.failed_steps,
          retry_count: result.retry_count,
          debug_count: result.debug_count,
          validation_count: result.validation_count,
          duration_ms: result.duration_ms,
          started_at: result.started_at,
          completed_at: result.completed_at,
        },
        steps: steps.map((s) => ({
          step_number: s.step_index,
          description: s.description,
          status:
            s.status === "SUCCESS"
              ? "success"
              : s.status === "FAILED"
                ? "failed"
                : "pending",
          message: s.error ?? undefined,
          output: s.output ? { raw: s.output } : null,
        })),
        totalSteps: result.total_steps,
        completedSteps: result.successful_steps + result.failed_steps,
        successfulSteps: result.successful_steps,
        failedSteps: result.failed_steps,
        hasFailed: result.failed_steps > 0,
        currentPhase:
          result.status === "SUCCESS"
            ? "Completed"
            : result.status === "FAILED"
              ? "Failed"
              : "Executing",
        executionPhase:
          result.status === "SUCCESS"
            ? "completed"
            : result.status === "FAILED"
              ? "failed"
              : "running",
      });

      if (result.status === "RUNNING" || result.status === "PENDING") {
        connect(sessionId);
      }
    } catch (error) {
      console.error(error);
      setError("Failed to load execution.");
    }
  }

  return {
    loading: state.loading,
    connected: state.connected,
    error: state.error,
    execution: state.execution,
    steps: state.steps,
    events: state.events,
    activeStep: state.activeStep,
    retryingStep: state.retryingStep,
    debuggingStep: state.debuggingStep,
    validating: state.validating,
    totalSteps: state.totalSteps,
    completedSteps: state.completedSteps,
    successfulSteps: state.successfulSteps,
    failedSteps: state.failedSteps,
    progress: state.progress,
    hasFailed: state.hasFailed,
    currentPhase: state.currentPhase,
    currentAction: state.currentAction,
    timeline: state.timeline,
    execute,
    setExecution,
    hydrate,
  };
}
