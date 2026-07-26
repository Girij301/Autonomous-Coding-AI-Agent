import { cva } from "class-variance-authority";

export const workspaceSidebarVariants = cva(
  [
    "flex",
    "flex-col",
    "shrink-0",

    "rounded-2xl",

    "border",
    "border-white/10",

    "bg-black/20",

    "backdrop-blur-2xl",

    "shadow-[0_10px_30px_rgba(0,0,0,0.18)]",

    "transition-all",
    "duration-300",
  ].join(" "),
  {
    variants: {
      collapsed: {
        true: ["w-[64px]", "p-3"],
        false: ["w-[260px]", "p-5"],
      },
    },
    defaultVariants: {
      collapsed: false,
    },
  }
);