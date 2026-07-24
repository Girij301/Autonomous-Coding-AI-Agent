import { cn } from "@/lib";
import { HeroStarfield } from "./HeroStarfield";
import { heroBackgroundVariants } from "./heroBackgroundVariants";

interface HeroBackgroundProps {
  className?: string;
}

export function HeroBackground({ className }: HeroBackgroundProps) {
  return (
    <div className={cn(heroBackgroundVariants(), "-bottom-32", className)}>
      <HeroStarfield />

      {/* Bottom Fade */}
      <div
        className="
          absolute
          inset-x-0
          bottom-0
          h-48
          bg-linear-to-b
          from-transparent
          to-[#050505]
        "
      />
    </div>
  );
}