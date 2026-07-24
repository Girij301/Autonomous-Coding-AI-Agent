import { cn } from "@/lib";
import logo from "@/assets/icons/logo.png";

interface NavbarBrandProps {
  className?: string;
}

export function NavbarBrand({
  className,
}: NavbarBrandProps) {
  return (
    <a
      href="/"
      className={cn(
        "flex items-center gap-3 select-none",
        className
      )}
    >
      <div
        className={cn(
          "flex h-10 w-10 items-center justify-center",
          "rounded-xl",
          "bg-white/10",
          "border border-white/10",
          "backdrop-blur-xl",
          "p-1.5"
        )}
      >
        <img
          src={logo}
          alt="ACB AI"
          className="h-full w-full object-contain"
          style={{
            filter:
              "brightness(0) saturate(100%) invert(75%) sepia(53%) saturate(1000%) hue-rotate(160deg) drop-shadow(0 0 6px rgba(56,189,248,0.6))",
          }}
        />
      </div>

      <div className="flex flex-col leading-none">
        <span className="font-heading text-xl tracking-tight">
          Autonomous
        </span>

        <span className="text-xs uppercase tracking-[0.3em] text-white/60">
          Coding Agent
        </span>
      </div>
    </a>
  );
}