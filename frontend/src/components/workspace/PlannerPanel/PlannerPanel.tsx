import { useEffect, useState } from "react";

import {
  LoaderCircle,
  Play,
  Plus,
  Route,
  Save,
  Trash2,
  X,
  Pencil,
} from "lucide-react";

import { useExecution } from "@/hooks";

import { Button, Input } from "@/components/ui";

import type { ActionType, PlanStep } from "@/services/planner";

interface PlannerPanelProps {
  sessionId: string;
  planId: number | null;
  status: string | null;
  plan: PlanStep[];
  loading: boolean;
  approving: boolean;
  saving: boolean;
  onApprove: () => void;
  onUpdatePlan: (steps: PlanStep[]) => Promise<boolean>;
}

const ACTION_OPTIONS: ActionType[] = [
  "create_directory",
  "create_file",
  "write_file",
  "append_file",
  "delete_file",
  "read_file",
  "list_directory",
  "run_terminal",
];

const EDITABLE_STATUSES = ["draft", "failed"];

function parseDependsOn(value: string): number[] {
  return value
    .split(",")
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
    .map((part) => Number(part))
    .filter((num) => !Number.isNaN(num));
}

export function PlannerPanel({
  sessionId,
  planId,
  status,
  plan,
  loading,
  approving,
  saving,
  onApprove,
  onUpdatePlan,
}: PlannerPanelProps) {
  const {
    activeStep,
    steps,
    loading: executing,
    execute,
  } = useExecution();

  const [editing, setEditing] = useState(false);
  const [draftSteps, setDraftSteps] = useState<PlanStep[]>([]);
  const [saveError, setSaveError] = useState<string | null>(null);

  const isEditable = status !== null && EDITABLE_STATUSES.includes(status);

  useEffect(() => {
    if (!editing) {
      setDraftSteps(plan);
    }
  }, [plan, editing]);

  function getStepStatus(stepNumber: number) {
    const executionStep = steps.find(
      (step) => step.step_number === stepNumber
    );

    if (!executionStep) {
      return "pending";
    }

    return executionStep.status;
  }

  function getStatusBadge(status: string) {
    switch (status) {
      case "success":
        return {
          label: "Completed",
          className:
            "border-green-400/20 bg-green-500/10 text-green-300",
        };

      case "failed":
        return {
          label: "Failed",
          className:
            "border-red-400/20 bg-red-500/10 text-red-300",
        };

      case "running":
        return {
          label: "Running",
          className:
            "border-cyan-400/20 bg-cyan-500/10 text-cyan-300",
        };

      default:
        return {
          label: "Pending",
          className:
            "border-white/10 bg-white/5 text-white/60",
        };
    }
  }

  function startEditing() {
    setDraftSteps(plan.map((step) => ({ ...step })));
    setSaveError(null);
    setEditing(true);
  }

  function cancelEditing() {
    setDraftSteps(plan);
    setSaveError(null);
    setEditing(false);
  }

  function updateDraftStep(
    index: number,
    changes: Partial<PlanStep>,
  ) {
    setDraftSteps((previous) =>
      previous.map((step, i) =>
        i === index ? { ...step, ...changes } : step,
      ),
    );
  }

  function deleteDraftStep(index: number) {
    setDraftSteps((previous) =>
      previous.filter((_, i) => i !== index),
    );
  }

  function moveDraftStep(index: number, direction: -1 | 1) {
    setDraftSteps((previous) => {
      const target = index + direction;

      if (target < 0 || target >= previous.length) {
        return previous;
      }

      const next = [...previous];
      [next[index], next[target]] = [next[target], next[index]];

      return next;
    });
  }

  function addDraftStep() {
    setDraftSteps((previous) => {
      const nextNumber =
        previous.length > 0
          ? Math.max(...previous.map((step) => step.step)) + 1
          : 1;

      return [
        ...previous,
        {
          step: nextNumber,
          action: "run_terminal",
          description: "New step",
          depends_on: [],
          parameters: {},
        },
      ];
    });
  }

  async function saveDraft() {
    setSaveError(null);

    // Renumber steps sequentially 1..N, remapping depends_on
    // references so they stay consistent after add/delete/reorder.
    const numberMap = new Map<number, number>();

    draftSteps.forEach((step, index) => {
      numberMap.set(step.step, index + 1);
    });

    const renumbered = draftSteps.map((step, index) => ({
      ...step,
      step: index + 1,
      depends_on: step.depends_on
        .map((dep) => numberMap.get(dep))
        .filter((dep): dep is number => dep !== undefined),
    }));

    const success = await onUpdatePlan(renumbered);

    if (success) {
      setEditing(false);
    } else {
      setSaveError(
        "Failed to save plan. Check that dependencies reference valid steps and there are no cycles.",
      );
    }
  }

  const displaySteps = editing ? draftSteps : plan;

  return (
    <section className="glass flex h-full min-h-0 flex-col rounded-2xl p-5">
      {/* Header */}

      <div className="mb-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div
            className="
              flex
              h-11
              w-11
              items-center
              justify-center
              rounded-xl
              bg-cyan-500/10
              text-cyan-300
            "
          >
            <Route className="h-5 w-5" />
          </div>

          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-semibold text-white">
                Execution Plan
              </h2>
            </div>

            <p className="mt-1 text-sm text-white/45">
              AI generated implementation roadmap
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {loading && (
            <span
              className="
                rounded-full
                border
                border-cyan-400/20
                bg-cyan-500/10
                px-3
                py-1
                text-xs
                text-cyan-300
              "
            >
              Planning...
            </span>
          )}

          {!editing && plan.length > 0 && isEditable && (
            <Button
              variant="glass"
              size="sm"
              leftIcon={<Pencil className="h-4 w-4" />}
              onClick={startEditing}
            >
              Edit
            </Button>
          )}

          {editing && (
            <>
              <Button
                variant="glass"
                size="sm"
                leftIcon={<X className="h-4 w-4" />}
                onClick={cancelEditing}
                disabled={saving}
              >
                Cancel
              </Button>

              <Button
                variant="glass"
                size="sm"
                leftIcon={<Save className="h-4 w-4" />}
                loading={saving}
                onClick={saveDraft}
              >
                Save Changes
              </Button>
            </>
          )}

          {!editing && plan.length > 0 && isEditable && (
            <button
              onClick={onApprove}
              disabled={approving}
              className="
                inline-flex
                items-center
                gap-2
                rounded-xl
                border
                border-emerald-500/20
                bg-emerald-500/10
                px-5
                py-2.5
                text-sm
                font-medium
                text-emerald-300
                transition-all
                duration-300
                hover:scale-[1.02]
                hover:border-emerald-500/40
                hover:bg-emerald-500/20
                disabled:cursor-not-allowed
                disabled:opacity-50
              "
            >
              {approving ? (
                <>
                  <LoaderCircle className="h-4 w-4 animate-spin" />
                  Approving...
                </>
              ) : status === "failed" ? (
                "Re-approve Plan"
              ) : (
                "Approve Plan"
              )}
            </button>
          )}

          {!editing && plan.length > 0 && status === "approved" && planId !== null && (
            <button
              onClick={() =>
                execute(sessionId, planId)
              }
              disabled={executing}
              className="
                inline-flex
                items-center
                gap-2
                rounded-xl
                border
                border-cyan-500/20
                bg-cyan-500/10
                px-5
                py-2.5
                text-sm
                font-medium
                text-cyan-300
                transition-all
                duration-300
                hover:scale-[1.02]
                hover:border-cyan-500/40
                hover:bg-cyan-500/20
                hover:shadow-[0_0_16px_rgba(34,211,238,0.12)]
                disabled:cursor-not-allowed
                disabled:opacity-50
              "
            >
              {executing ? (
                <>
                  <LoaderCircle className="h-4 w-4 animate-spin" />
                  Executing...
                </>
              ) : (
                <>
                  <Play className="h-4 w-4" />
                  Execute
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {saveError && (
        <div
          className="
            mb-4
            rounded-xl
            border
            border-red-400/20
            bg-red-500/10
            px-4
            py-3
            text-sm
            text-red-300
          "
        >
          {saveError}
        </div>
      )}

      {/* Content */}

      <div
        className="
          min-h-0
          flex-1
          overflow-y-auto
          rounded-xl
          border
          border-white/10
          bg-black/20
          p-4
        "
      >
        {displaySteps.length === 0 ? (
          <div className="flex h-full items-center justify-center">
            <div className="max-w-sm text-center">
              <h3 className="text-lg font-medium text-white">
                No execution plan
              </h3>

              <p className="mt-3 text-sm leading-6 text-white/50">
                Ask ACB AI to build, debug or improve a
                project. The generated execution plan
                will appear here before execution starts.
              </p>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            {displaySteps.map((step, index) => {
              const stepStatus = getStepStatus(step.step);
              const badge = getStatusBadge(stepStatus);

              const isActive = activeStep === step.step;

              if (editing) {
                return (
                  <div
                    key={index}
                    className="
                      rounded-xl
                      border
                      border-white/10
                      bg-white/5
                      p-4
                      space-y-3
                    "
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className="
                          flex
                          h-9
                          w-9
                          shrink-0
                          items-center
                          justify-center
                          rounded-full
                          bg-white/10
                          text-sm
                          font-semibold
                          text-white/60
                        "
                      >
                        {index + 1}
                      </div>

                      <Input
                        value={step.description}
                        onChange={(e) =>
                          updateDraftStep(index, {
                            description: e.target.value,
                          })
                        }
                        placeholder="Step description"
                        className="flex-1"
                      />

                      <div className="flex items-center gap-1">
                        <button
                          type="button"
                          onClick={() => moveDraftStep(index, -1)}
                          disabled={index === 0}
                          className="
                            rounded-lg
                            border
                            border-white/10
                            bg-white/5
                            px-2
                            py-1.5
                            text-xs
                            text-white/60
                            disabled:opacity-30
                          "
                        >
                          ↑
                        </button>

                        <button
                          type="button"
                          onClick={() => moveDraftStep(index, 1)}
                          disabled={index === draftSteps.length - 1}
                          className="
                            rounded-lg
                            border
                            border-white/10
                            bg-white/5
                            px-2
                            py-1.5
                            text-xs
                            text-white/60
                            disabled:opacity-30
                          "
                        >
                          ↓
                        </button>

                        <button
                          type="button"
                          onClick={() => deleteDraftStep(index)}
                          className="
                            rounded-lg
                            border
                            border-red-400/20
                            bg-red-500/10
                            px-2
                            py-1.5
                            text-red-300
                          "
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </div>

                    <div className="flex items-center gap-3">
                      <select
                        value={step.action}
                        onChange={(e) =>
                          updateDraftStep(index, {
                            action: e.target.value as ActionType,
                          })
                        }
                        className="
                          rounded-lg
                          border
                          border-white/10
                          bg-black/20
                          px-3
                          py-2
                          text-xs
                          uppercase
                          tracking-wider
                          text-white/70
                        "
                      >
                        {ACTION_OPTIONS.map((action) => (
                          <option key={action} value={action}>
                            {action}
                          </option>
                        ))}
                      </select>

                      <Input
                        value={step.depends_on.join(", ")}
                        onChange={(e) =>
                          updateDraftStep(index, {
                            depends_on: parseDependsOn(e.target.value),
                          })
                        }
                        placeholder="Depends on step # (comma separated)"
                        className="flex-1"
                      />
                    </div>
                  </div>
                );
              }

              return (
                <div
                  key={step.step}
                  className={`
                    rounded-xl
                    border
                    p-4
                    transition-all
                    duration-300
                    ${
                      isActive
                        ? `
                          border-cyan-400/40
                          bg-cyan-500/10
                          shadow-[0_0_20px_rgba(34,211,238,0.08)]
                        `
                        : `
                          border-white/10
                          bg-white/5
                          hover:bg-white/10
                        `
                    }
                  `}
                >
                  <div className="flex items-start gap-4">
                    <div
                      className={`
                        flex
                        h-9
                        w-9
                        shrink-0
                        items-center
                        justify-center
                        rounded-full
                        text-sm
                        font-semibold
                        transition-all
                        duration-300
                        ${
                          stepStatus === "success"
                            ? `
                              bg-green-500/20
                              text-green-300
                            `
                            : stepStatus === "failed"
                            ? `
                              bg-red-500/20
                              text-red-300
                            `
                            : isActive
                            ? `
                              bg-cyan-500/20
                              text-cyan-300
                            `
                            : `
                              bg-white/10
                              text-white/60
                            `
                        }
                      `}
                    >
                      {step.step}
                    </div>

                    <div className="min-w-0 flex-1">
                      <div className="flex items-start justify-between gap-3">
                        <p className="text-sm font-medium text-white">
                          {step.description}
                        </p>

                        <span
                          className={`
                            rounded-full
                            border
                            px-2.5
                            py-1
                            text-[11px]
                            font-medium
                            whitespace-nowrap
                            ${badge.className}
                          `}
                        >
                          {badge.label}
                        </span>
                      </div>

                      <p
                        className="
                          mt-2
                          text-xs
                          uppercase
                          tracking-wider
                          text-white/40
                        "
                      >
                        {step.action}
                        {step.depends_on.length > 0 && (
                          <span className="ml-2 normal-case tracking-normal text-white/30">
                            depends on: {step.depends_on.join(", ")}
                          </span>
                        )}
                      </p>
                    </div>
                  </div>
                </div>
              );
            })}

            {editing && (
              <Button
                variant="glass"
                size="sm"
                leftIcon={<Plus className="h-4 w-4" />}
                onClick={addDraftStep}
                className="w-full justify-center"
              >
                Add Step
              </Button>
            )}
          </div>
        )}
      </div>
    </section>
  );
}