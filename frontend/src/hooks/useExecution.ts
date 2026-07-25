import { useEffect, useRef } from "react";

import {
  ExecutionService,
  ExecutionWebSocketService,
  type ExecutionEvent,
} from "@/services/execution";

import { useExecutionStore, useWorkspaceStore } from "@/store";

export function useExecution() {
  const websocketRef = useRef<ExecutionWebSocketService | null>(null);

  const { state, dispatch, reset, setConnected, setError, setExecution } =
    useExecutionStore();

  const { refreshExplorer } = useWorkspaceStore();

  useEffect(() => {
    return () => {
      websocketRef.current?.disconnect();
      websocketRef.current = null;
    };
  }, []);

  function connect(sessionId: string) {
    if (websocketRef.current) {
      websocketRef.current.disconnect();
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

          websocketRef.current = null;

          setConnected(false);
        }
      },

      () => {
        setConnected(true);
      },

      () => {
        setConnected(false);
        websocketRef.current = null;
      },

      () => {
        setConnected(false);
        setError("WebSocket connection failed.");
      },

      // NEW: called when reconnect attempts are exhausted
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
                  workspace: "",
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
          websocketRef.current = null;
          setConnected(false);
        }
      },
    );

    websocketRef.current = websocket;
  }

  async function execute(
    sessionId: string,
    task: string,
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
        task,
      });
    } catch (error) {
      console.error(error);

      setError("Failed to execute the plan.");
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
  };
}