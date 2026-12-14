import { useEffect, useState } from "react";
import { useExecutionStore } from "@/store/execution.store";

import { useWorkspaceStore } from "@/store";

import { ChatPanel } from "../ChatPanel";
import { PlannerPanel } from "../PlannerPanel";
import { AgentActivity } from "../AgentActivity";
import { HistoryPanel } from "../HistoryPanel";

import {
  useChat,
  usePlanner,
} from "@/hooks";

import { workspaceContentVariants } from "./workspaceContentVariants";

export function WorkspaceContent() {
  const sessionId = useExecutionStore((store) => store.executionId);

  const planner = usePlanner();

  const { layout } = useWorkspaceStore();

  const chat = useChat(sessionId as string, (enrichedTask) => {
    planner.createPlan(sessionId as string, enrichedTask);
  });

  const [switchingSession, setSwitchingSession] = useState(false);

  useEffect(() => {
    if (!sessionId) return;

    let cancelled = false;

    setSwitchingSession(true);

    Promise.all([chat.hydrate(), planner.hydrate(sessionId)]).finally(() => {
      if (!cancelled) {
        setSwitchingSession(false);
      }
    });

    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  if (!sessionId) {
    return null;
  }

  return (
    <main
      className={`
        ${workspaceContentVariants()}
        transition-opacity
        duration-300
        ${switchingSession ? "opacity-40" : "opacity-100"}
      `}
    >
      <div className="flex h-full min-h-0 flex-1 flex-col gap-4">
        {layout.selectedView === "chat" && (
          <ChatPanel
            messages={chat.messages}
            loading={chat.loading}
            onSend={chat.sendMessage}
            onSelectOption={chat.answerActiveQuestion}
          />
        )}

        {layout.selectedView === "planner" && (
          <PlannerPanel
            sessionId={sessionId}
            planId={planner.planId}
            status={planner.status}
            plan={planner.plan}
            loading={planner.loading}
            approving={planner.approving}
            saving={planner.saving}
            onApprove={planner.approvePlan}
            onUpdatePlan={planner.updatePlan}
          />
        )}
        {layout.selectedView === "history" && <HistoryPanel />}
        {layout.selectedView === "workspace" && (
          <div className="grid h-full min-h-0 gap-5 xl:grid-cols-[320px_minmax(0,1fr)]">
            {/* Chat */}
            <div className="h-full min-h-0 overflow-hidden">
              <ChatPanel
                messages={chat.messages}
                loading={chat.loading}
                onSend={chat.sendMessage}
                onSelectOption={chat.answerActiveQuestion}
              />
            </div>

            {/* Planner + Agent */}
            <div className="flex min-h-0 flex-col gap-4">

              {planner.plan.length > 0 && (
                <div
                  className="flex-shrink-0 overflow-hidden transition-all duration-500 h-80"
                >
                  <PlannerPanel
                    sessionId={sessionId}
                    planId={planner.planId}
                    status={planner.status}
                    plan={planner.plan}
                    loading={planner.loading}
                    approving={planner.approving}
                    saving={planner.saving}
                    onApprove={planner.approvePlan}
                    onUpdatePlan={planner.updatePlan}
                  />
                </div>
              )}

              {/* Agent Activity fills remaining height */}
              <div className="min-h-0 flex-1 overflow-hidden">
                <AgentActivity />
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}