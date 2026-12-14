import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import {
    Clock,
    ChevronDown,
    ChevronRight,
    CheckCircle2,
    XCircle,
    LoaderCircle,
    History as HistoryIcon,
} from "lucide-react";

import { ExecutionService } from "@/services/execution";

import type {
    ExecutionHistoryItem,
    ExecutionStepItem,
} from "@/services/execution";

function formatDate(value: string) {
    return new Date(value).toLocaleString([], {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
    });
}

function formatDuration(durationMs: number) {
    if (!durationMs) {
        return "0s";
    }

    const seconds = Math.floor(durationMs / 1000);

    if (seconds < 60) {
        return `${seconds}s`;
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;

    return `${minutes}m ${remainingSeconds}s`;
}

function StatusBadge({ status }: { status: string }) {
    const normalized = status.toUpperCase();

    if (normalized === "SUCCESS") {
        return (
            <span className="flex items-center gap-1 rounded-full border border-green-400/20 bg-green-500/10 px-2.5 py-1 text-[11px] font-medium text-green-300">
                <CheckCircle2 className="h-3 w-3" />
                Success
            </span>
        );
    }

    if (normalized === "FAILED") {
        return (
            <span className="flex items-center gap-1 rounded-full border border-red-400/20 bg-red-500/10 px-2.5 py-1 text-[11px] font-medium text-red-300">
                <XCircle className="h-3 w-3" />
                Failed
            </span>
        );
    }

    return (
        <span className="flex items-center gap-1 rounded-full border border-cyan-400/20 bg-cyan-500/10 px-2.5 py-1 text-[11px] font-medium text-cyan-300">
            <LoaderCircle className="h-3 w-3 animate-spin" />
            {status}
        </span>
    );
}

function StepRow({ step }: { step: ExecutionStepItem }) {
    const failed = step.status.toUpperCase() === "FAILED";

    return (
        <div className="rounded-lg border border-white/10 bg-black/20 p-3">
            <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                    <span className="rounded-full bg-white/10 px-2 py-0.5 text-[11px] text-white/60">
                        Step {step.step_index}
                    </span>

                    <span className="text-sm text-white/80">
                        {step.action}
                    </span>
                </div>

                <StatusBadge status={step.status} />
            </div>

            <p className="mt-2 text-xs leading-6 text-white/50">
                {step.description}
            </p>

            {failed && step.error && (
                <p className="mt-2 rounded-md border border-red-400/20 bg-red-500/5 p-2 text-xs text-red-300">
                    {step.error}
                </p>
            )}
        </div>
    );
}

function ExecutionRow({ item }: { item: ExecutionHistoryItem }) {
    const [expanded, setExpanded] = useState(false);
    const [steps, setSteps] = useState<ExecutionStepItem[] | null>(null);
    const [loadingSteps, setLoadingSteps] = useState(false);
    const navigate = useNavigate();

    function openSession(e: React.MouseEvent) {
        e.stopPropagation();
        navigate(`/workspace/${item.session_id}`);
    }

    async function toggle() {
        const next = !expanded;

        setExpanded(next);

        if (next && steps === null) {
            setLoadingSteps(true);

            try {
                const result = await ExecutionService.getSteps(item.id);

                setSteps(result);
            } catch (error) {
                console.error("Failed loading execution steps:", error);

                setSteps([]);
            } finally {
                setLoadingSteps(false);
            }
        }
    }

    return (
        <div className="rounded-xl border border-white/10 bg-white/5 transition-all duration-300">
            <button
                type="button"
                onClick={toggle}
                className="flex w-full items-center justify-between gap-3 p-4 text-left"
            >
                <div className="flex items-center gap-3">
                    {expanded ? (
                        <ChevronDown className="h-4 w-4 shrink-0 text-white/50" />
                    ) : (
                        <ChevronRight className="h-4 w-4 shrink-0 text-white/50" />
                    )}

                    <div>
                        <p className="text-sm font-medium text-white">
                            {item.display_name ?? `Execution #${item.id}`}
                        </p>

                        <p className="mt-1 flex items-center gap-1 text-xs text-white/40">
                            <Clock className="h-3 w-3" />
                            {formatDate(item.started_at)}
                        </p>
                    </div>
                </div>

                <div className="flex items-center gap-4">
                    <span className="text-xs text-white/50">
                        {item.successful_steps}/{item.total_steps} steps
                    </span>

                    <span className="text-xs text-white/50">
                        {formatDuration(item.duration_ms)}
                    </span>

                    <button
                        type="button"
                        onClick={openSession}
                        className="rounded-full border border-cyan-400/20 bg-cyan-500/10 px-2.5 py-1 text-[11px] font-medium text-cyan-300 transition hover:border-cyan-400/40 hover:bg-cyan-500/20"
                        title="Open this session"
                    >
                        Open
                    </button>

                    <StatusBadge status={item.status} />
                </div>
            </button>

            {expanded && (
                <div className="space-y-2 border-t border-white/10 p-4">
                    {loadingSteps && (
                        <div className="flex items-center gap-2 text-sm text-white/50">
                            <LoaderCircle className="h-4 w-4 animate-spin" />
                            Loading steps...
                        </div>
                    )}

                    {!loadingSteps && steps?.length === 0 && (
                        <p className="text-sm text-white/40">No steps recorded.</p>
                    )}

                    {!loadingSteps &&
                        steps?.map((step) => <StepRow key={step.id} step={step} />)}
                </div>
            )}
        </div>
    );
}

export function HistoryPanel() {
    const [executions, setExecutions] = useState<ExecutionHistoryItem[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        let cancelled = false;

        async function load() {
            setLoading(true);
            setError(null);

            try {
                const result = await ExecutionService.list();

                if (!cancelled) {
                    setExecutions(result);
                }
            } catch (err) {
                console.error("Failed loading execution history:", err);

                if (!cancelled) {
                    setError("Failed to load execution history.");
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        load();

        return () => {
            cancelled = true;
        };
    }, []);

    return (
        <section className="glass flex h-full min-h-0 flex-col rounded-2xl p-5">
            <div className="mb-5 flex items-center justify-between">
                <div>
                    <h2 className="text-lg font-semibold text-white">
                        Execution History
                    </h2>

                    <p className="mt-1 text-sm text-white/50">
                        Your recent executions
                    </p>
                </div>

                <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-white/60">
                    {executions.length} Total
                </span>
            </div>

            <div className="min-h-0 flex-1 overflow-y-auto rounded-2xl border border-white/10 bg-black/20 p-4">
                {loading && (
                    <div className="flex h-full items-center justify-center gap-2 text-sm text-white/50">
                        <LoaderCircle className="h-4 w-4 animate-spin" />
                        Loading history...
                    </div>
                )}

                {!loading && error && (
                    <div className="flex h-full items-center justify-center text-sm text-red-300">
                        {error}
                    </div>
                )}

                {!loading && !error && executions.length === 0 && (
                    <div className="flex h-full items-center justify-center">
                        <div className="text-center">
                            <HistoryIcon className="mx-auto h-10 w-10 text-white/20" />

                            <p className="mt-4 text-sm font-medium text-white/70">
                                No executions yet
                            </p>

                            <p className="mt-2 text-xs leading-6 text-white/40">
                                Run a plan to see its history here.
                            </p>
                        </div>
                    </div>
                )}

                {!loading && !error && executions.length > 0 && (
                    <div className="space-y-3">
                        {executions.map((item) => (
                            <ExecutionRow key={item.id} item={item} />
                        ))}
                    </div>
                )}
            </div>
        </section>
    );
}