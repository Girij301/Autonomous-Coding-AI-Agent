import { Bot, CheckCircle2, Code2, Terminal, Loader2 } from "lucide-react";

import { Card } from "@/components/ui";

export function DashboardWindow() {
  return (
    <Card
      variant="interactive"
      className="
        relative
        w-full
        max-w-6xl
        overflow-hidden
        transition-all
        duration-300
        hover:-translate-y-1
        rounded-3xl
        p-0
        shadow-2xl
        shadow-cyan-500/10
      "
    >
      {/* Window Header */}
      <div className="flex items-center justify-between border-b border-white/10 bg-white/[0.02] px-6 py-4">
        <div className="flex items-center gap-3">
          <span className="text-sm font-semibold text-white">ACB AI</span>
          <span className="text-xs text-white/40">
            Autonomous Development Workspace
          </span>
        </div>

        <div className="flex items-center gap-2 rounded-full border border-amber-500/20 bg-amber-500/10 px-3 py-1.5 text-xs font-medium text-amber-300">
          <div className="h-1.5 w-1.5 rounded-full bg-amber-400" />
          Idle
        </div>
      </div>

      {/* Dashboard */}
      <div className="grid h-136 grid-cols-[280px_1fr_280px] gap-3 bg-neutral-950 p-3">
        {/* Left */}
        <div className="rounded-2xl border border-white/10 bg-white/[0.02]">
          <div className="border-b border-white/10 p-5">
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-cyan-500/10 p-2">
                <Bot className="h-4 w-4 text-cyan-400" />
              </div>
              <span className="font-medium text-white">AI Engineer</span>
            </div>
          </div>

          <div className="space-y-5 p-5">
            <div>
              <p className="text-xs uppercase tracking-wide text-white/40">
                Goal
              </p>
              <p className="mt-2 text-sm text-white/80">
                Build an ecommerce platform.
              </p>
            </div>

            <div>
              <p className="text-xs uppercase tracking-wide text-white/40">
                Planning
              </p>
              <div className="mt-2 flex items-center gap-2 text-sm text-cyan-300">
                <Loader2 className="h-4 w-4 animate-spin" />
                Creating execution plan...
              </div>
            </div>

            <div>
              <p className="text-xs uppercase tracking-wide text-white/40">
                Thinking
              </p>
              <div className="mt-2 flex items-center gap-2">
                <span className="text-sm text-white/60">
                  Analyzing project structure
                </span>
                <span className="flex gap-1">
                  <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-cyan-400" />
                  <span
                    className="h-1.5 w-1.5 animate-pulse rounded-full bg-cyan-400"
                    style={{ animationDelay: "200ms" }}
                  />
                  <span
                    className="h-1.5 w-1.5 animate-pulse rounded-full bg-cyan-400"
                    style={{ animationDelay: "400ms" }}
                  />
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Center */}
        <div className="rounded-2xl border border-white/10 bg-white/[0.015]">
          <div className="border-b border-white/10 px-6 py-4">
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-violet-500/10 p-2">
                <Code2 className="h-4 w-4 text-violet-400" />
              </div>
              <span className="font-medium text-white">app.py</span>
            </div>
          </div>

          <pre className="overflow-hidden p-6 text-sm leading-7 text-white/75">
            {`class AutonomousAgent:

    def execute(self):
        plan = planner.create()

        executor.run(plan)

        validator.verify()

        return "Success"
`}
            <span className="animate-pulse text-cyan-400">▋</span>
          </pre>
        </div>

        {/* Right */}
        <div className="rounded-2xl border border-white/10 bg-white/[0.02]">
          <div className="border-b border-white/10 p-5">
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-emerald-500/10 p-2">
                <Terminal className="h-4 w-4 text-emerald-400" />
              </div>
              <span className="font-medium text-white">Execution</span>
            </div>
          </div>

          <div className="space-y-4 p-5">
            {[
              "Planning",
              "Generating Code",
              "Running Docker",
              "Validation",
              "Completed",
            ].map((step) => (
              <div key={step} className="flex items-center gap-3">
                <div className="relative">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                  <span className="absolute inset-0 animate-ping rounded-full bg-emerald-400/40 blur-sm" />
                </div>
                <span className="text-sm text-white/75">{step}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Status Bar */}
      <div className="flex items-center justify-between border-t border-white/10 bg-white/[0.02] px-6 py-3 text-xs text-white/50">
        <div className="flex items-center gap-2">
          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
          Workspace Ready
        </div>
        <div className="flex items-center gap-4">
          <span>
            Phase: <span className="text-white/70">Idle</span>
          </span>
          <span>
            Progress: <span className="text-white/70">0%</span>
          </span>
        </div>
      </div>
    </Card>
  );
}