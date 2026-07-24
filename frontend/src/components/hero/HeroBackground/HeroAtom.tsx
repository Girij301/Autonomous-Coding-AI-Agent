import { cn } from "@/lib";

interface HeroAtomProps {
    className?: string;
}

const RINGS = [
    { rotateZ: 0, tint: "125,211,252", duration: "14s", reverse: false },
    { rotateZ: 90, tint: "199,225,255", duration: "20s", reverse: true },
];

export function HeroAtom({ className }: HeroAtomProps) {
    return (
        <div
            className={cn(
                "absolute left-1/2 top-1/2 h-80 w-80 -translate-x-1/2 -translate-y-1/2",
                className
            )}
            style={{ perspective: "700px" }}
        >
            {/* Outer soft corona */}
            <div
                className="absolute left-1/2 top-1/2 h-72 w-72 -translate-x-1/2 -translate-y-1/2 rounded-full blur-[70px]"
                style={{
                    background:
                        "radial-gradient(circle, rgba(120,190,255,0.18) 0%, rgba(120,190,255,0) 70%)",
                }}
            />

            {/* Core glow bloom */}
            <div
                className="absolute left-1/2 top-1/2 h-24 w-24 -translate-x-1/2 -translate-y-1/2 rounded-full blur-[34px]"
                style={{
                    background:
                        "radial-gradient(circle, rgba(255,224,150,0.65) 0%, rgba(255,160,80,0.3) 45%, rgba(255,160,80,0) 72%)",
                }}
            />

            {/* Nucleus */}
            <div
                className="absolute left-1/2 top-1/2 h-5 w-5 -translate-x-1/2 -translate-y-1/2 rounded-full"
                style={{
                    background:
                        "radial-gradient(circle at 35% 30%, #ffffff 0%, #ffe9a8 25%, #ffb457 55%, #ff7a30 100%)",
                    boxShadow:
                        "0 0 14px 4px rgba(255,214,120,0.9), 0 0 34px 12px rgba(255,150,60,0.5), 0 0 64px 22px rgba(255,120,40,0.2)",
                }}
            />

            {/* Rings */}
            <div className="relative h-full w-full" style={{ transformStyle: "preserve-3d" }}>
                {RINGS.map((ring) => (
                    <div
                        key={ring.rotateZ}
                        className="absolute inset-0 rounded-full"
                        style={{
                            transformStyle: "preserve-3d",
                            transform: `rotateX(72deg) rotateZ(${ring.rotateZ}deg)`,
                            border: `1px solid rgba(${ring.tint},0.35)`,
                            boxShadow: `0 0 14px rgba(${ring.tint},0.2)`,
                        }}
                    >
                        <div
                            className="absolute inset-0 animate-spin rounded-full"
                            style={{
                                animationDuration: ring.duration,
                                animationDirection: ring.reverse ? "reverse" : "normal",
                                animationTimingFunction: "linear",
                                animationIterationCount: "infinite",
                            }}
                        >
                            <div
                                className="absolute -top-[5px] left-1/2 h-[10px] w-[10px] -translate-x-1/2 rounded-full"
                                style={{
                                    background: "#ffffff",
                                    boxShadow: `0 0 8px 3px rgba(255,255,255,0.9), 0 0 18px 7px rgba(${ring.tint},0.65)`,
                                }}
                            />
                        </div>
                    </div>
                ))}
            </div>

            {/* Ambient dust particles */}
            {[
                { top: "20%", left: "15%", size: 2, delay: "0s" },
                { top: "70%", left: "80%", size: 1.5, delay: "1.2s" },
                { top: "85%", left: "30%", size: 1.8, delay: "2.4s" },
                { top: "10%", left: "75%", size: 1.4, delay: "0.6s" },
            ].map((p, i) => (
                <div
                    key={i}
                    className="absolute animate-pulse rounded-full bg-cyan-100"
                    style={{
                        top: p.top,
                        left: p.left,
                        width: p.size,
                        height: p.size,
                        opacity: 0.5,
                        animationDelay: p.delay,
                        animationDuration: "3.5s",
                    }}
                />
            ))}
        </div>
    );
}