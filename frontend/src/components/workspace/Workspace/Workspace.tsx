import { useEffect } from "react";
import { useExecutionStore } from "@/store/execution.store";
import { useExecution } from "@/hooks";

import {
  WorkspaceHeader,
  WorkspaceMain,
  WorkspaceStatusBar,
} from "@/components/workspace";

interface WorkspaceProps {
  executionId?: string;
}

export function Workspace({ executionId }: WorkspaceProps) {
  const setExecutionId = useExecutionStore((store) => store.setExecutionId);
  const { hydrate } = useExecution();

  useEffect(() => {
    setExecutionId(executionId ?? null);

    if (executionId) {
      hydrate(executionId);
    }
  }, [executionId]);

  return (
    <main className="flex h-screen min-h-0 flex-col overflow-hidden bg-background text-white">
      <WorkspaceHeader />

      <div className="flex-1 min-h-0 overflow-hidden">
        <WorkspaceMain />
      </div>

      <WorkspaceStatusBar />
    </main>
  );
}