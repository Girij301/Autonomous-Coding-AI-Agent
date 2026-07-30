import { useMemo} from "react";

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
  const sessionId = useMemo(
    () => crypto.randomUUID(),
    []
  );

  const planner = usePlanner();

  const { layout } = useWorkspaceStore();

  const {
    messages,
    loading,
    sendMessage,
    answerActiveQuestion,
  } = useChat(sessionId, (enrichedTask) => {
    planner.createPlan(sessionId, enrichedTask);
  });


  return (
    <main className={workspaceContentVariants()}>
      <div className="flex h-full min-h-0 flex-1 flex-col gap-4">
        {layout.selectedView === "chat" && (
          <ChatPanel
            messages={messages}
            loading={loading}
            onSend={sendMessage}
            onSelectOption={answerActiveQuestion}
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
                messages={messages}
                loading={loading}
                onSend={sendMessage}
                onSelectOption={answerActiveQuestion}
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