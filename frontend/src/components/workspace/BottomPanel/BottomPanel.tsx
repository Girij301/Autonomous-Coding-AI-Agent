import {
  AlertCircle,
  FileText,
  XCircle,
} from "lucide-react";
import { useState } from "react";

import { useExecution } from "@/hooks";

type BottomTab = "problems" | "output";

interface ValidationFailure {
  validator: string;
  stdout: string | null;
  stderr: string | null;
}

export function BottomPanel() {
  const { timeline, failedSteps } = useExecution();

  const [activeTab, setActiveTab] =
    useState<BottomTab>("problems");

  const stepFailures = timeline.filter(
    (entry) =>
      entry.type === "step_completed" &&
      entry.payload?.status !== "SUCCESS",
  );

  const validationFailures = timeline.filter(
    (entry) =>
      entry.type === "validation_completed" &&
      entry.payload?.success === false,
  );

  const totalProblems =
    failedSteps + validationFailures.length;

  function Tab({
    id,
    icon,
    label,
    disabled = false,
    count,
  }: {
    id: BottomTab;
    icon: React.ReactNode;
    label: string;
    disabled?: boolean;
    count?: number;
  }) {
    const active = activeTab === id;

    return (
      <button
        disabled={disabled}
        title={disabled ? `${label} (Coming Soon)` : label}
        onClick={() => !disabled && setActiveTab(id)}
        className={`
          flex
          items-center
          gap-2
          rounded-lg
          border
          px-3
          py-2
          text-sm
          transition-all
          duration-200
          ${
            active
              ? "border-cyan-500/20 bg-cyan-500/10 text-cyan-300"
              : disabled
                ? "cursor-not-allowed border-transparent text-white/30 opacity-50"
                : "border-transparent text-white/60 hover:bg-white/5 hover:text-white"
          }
        `}
      >
        {icon}
        {label}
        {typeof count === "number" && count > 0 && (
          <span className="rounded-full bg-red-500/20 px-1.5 text-[11px] text-red-300">
            {count}
          </span>
        )}
      </button>
    );
  }

  return (
    <section
      className="
        glass
        flex
        h-56
        flex-shrink-0
        flex-col
        overflow-hidden
        rounded-2xl
        border
        border-white/10
      "
    >
      {/* Header */}

      <div
        className="
          flex
          items-center
          gap-2
          border-b
          border-white/10
          px-4
          py-3
        "
      >
        <Tab
          id="problems"
          icon={<AlertCircle className="h-4 w-4" />}
          label="Problems"
          count={totalProblems}
        />

        <Tab
          id="output"
          disabled
          icon={<FileText className="h-4 w-4" />}
          label="Output"
        />
      </div>

      {/* Content */}

      <div className="flex-1 overflow-y-auto bg-black/20 p-4">
        {activeTab === "problems" && (
          <>
            {stepFailures.length === 0 &&
            validationFailures.length === 0 ? (
              <div className="flex h-full items-center justify-center">
                <div className="text-center">
                  <AlertCircle className="mx-auto h-10 w-10 text-white/20" />

                  <p className="mt-4 text-sm font-medium text-white/70">
                    No problems
                  </p>

                  <p className="mt-2 max-w-lg text-xs leading-6 text-white/40">
                    Failed steps or validation checks from the
                    current execution will appear here.
                  </p>
                </div>
              </div>
            ) : (
              <div className="space-y-2">
                {stepFailures.map((entry) => {
                  const output = entry.payload?.output as
                    | Record<string, unknown>
                    | undefined;

                  const detail =
                    (entry.payload?.error as string | undefined) ??
                    (output?.error as string | undefined);

                  return (
                    <div
                      key={entry.id}
                      className="rounded-lg border border-red-400/20 bg-red-500/5 p-3"
                    >
                      <div className="flex items-center gap-2">
                        <XCircle className="h-4 w-4 shrink-0 text-red-400" />

                        <span className="text-xs font-medium text-red-300">
                          {entry.step_number !== null
                            ? `Step ${entry.step_number}`
                            : "Execution"}
                        </span>
                      </div>

                      <p className="mt-2 text-sm text-white/80">
                        {entry.message}
                      </p>

                      {detail && (
                        <p className="mt-1 rounded-md border border-red-400/10 bg-black/20 p-2 text-xs leading-5 text-white/50">
                          {detail}
                        </p>
                      )}
                    </div>
                  );
                })}

                {validationFailures.map((entry) => {
                  const failures =
                    (entry.payload?.failures as
                      | ValidationFailure[]
                      | undefined) ?? [];

                  return (
                    <div
                      key={entry.id}
                      className="rounded-lg border border-red-400/20 bg-red-500/5 p-3"
                    >
                      <div className="flex items-center gap-2">
                        <XCircle className="h-4 w-4 shrink-0 text-red-400" />

                        <span className="text-xs font-medium text-red-300">
                          Validation
                        </span>
                      </div>

                      <p className="mt-2 text-sm text-white/80">
                        {entry.message}
                      </p>

                      {failures.map((failure, index) => (
                        <div
                          key={`${entry.id}-${index}`}
                          className="mt-2 rounded-md border border-red-400/10 bg-black/20 p-2"
                        >
                          <p className="text-xs font-medium text-white/60">
                            {failure.validator}
                          </p>

                          {failure.stderr && (
                            <pre className="mt-1 whitespace-pre-wrap break-words text-xs leading-5 text-white/50">
                              {failure.stderr}
                            </pre>
                          )}

                          {!failure.stderr && failure.stdout && (
                            <pre className="mt-1 whitespace-pre-wrap break-words text-xs leading-5 text-white/50">
                              {failure.stdout}
                            </pre>
                          )}
                        </div>
                      ))}
                    </div>
                  );
                })}
              </div>
            )}
          </>
        )}
      </div>
    </section>
  );
}