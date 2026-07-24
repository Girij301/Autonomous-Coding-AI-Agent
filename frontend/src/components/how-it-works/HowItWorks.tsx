import { BrainCircuit, Code2, ListChecks, Rocket, Wrench } from "lucide-react";

import { FadeUp } from "@/components/animations";
import { Heading } from "@/components/ui";

import { howItWorksVariants, timelineVariants } from "./howItWorksVariants";
import { TimelineStep } from "./TimelineStep";

export function HowItWorks() {
  return (
    <section id="documentation" className={howItWorksVariants()}>
      <div className="max-w-3xl text-center">
        <Heading level="h2">How It Works</Heading>

        <p className="mt-6 text-lg text-white/70">
          From idea to production, your AI engineer manages the complete
          software development lifecycle.
        </p>
      </div>

      <div className={timelineVariants()}>
        <FadeUp delay={100}>
          <TimelineStep
            number="01"
            icon={BrainCircuit}
            title="Describe your goal"
            description="Tell the AI engineer what you want to build in plain language"
          />
        </FadeUp>

        <FadeUp delay={200}>
          <TimelineStep
            number="02"
            icon={ListChecks}
            title="AI generates a plan"
            description="It breaks your goal into a structured execution plan, no manual task-splitting required."
          />
        </FadeUp>

        <FadeUp delay={300}>
          <TimelineStep
            number="03"
            icon={Code2}
            title="Execute the Code"
            description="Every step executes in an isolated Docker container, so nothing touches your local environment unsafely"
          />
        </FadeUp>

        <FadeUp delay={400}>
          <TimelineStep
            number="04"
            icon={Wrench}
            title="Self-healing on failure"
            description="If something breaks, the agent reads the logs, diagnoses the issue, and retries automatically."
          />
        </FadeUp>

        <FadeUp delay={500}>
          <TimelineStep
            number="05"
            icon={Rocket}
            title="Ship when it's validated"
            description="Once tests pass, your project is ready To download"
          />
        </FadeUp>
      </div>
    </section>
  );
}
