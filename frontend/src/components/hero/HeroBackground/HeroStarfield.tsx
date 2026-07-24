import { useEffect, useRef } from "react";

import { cn } from "@/lib";

interface HeroStarfieldProps {
    className?: string;
    starCount?: number;
}

interface Star {
    x: number;
    y: number;
    ox: number;
    oy: number;
    vx: number;
    vy: number;
    r: number;
    baseAlpha: number;
    twinkleSpeed: number;
    twinklePhase: number;
    bright: boolean;
    tint: string;
}

const REPEL_RADIUS = 120;
const REPEL_STRENGTH = 1800;
const SPRING = 0.02;
const FRICTION = 0.9;

const TINTS = [
    "255,255,255",
    "220,230,255",
    "255,244,220",
    "200,220,255",
];

export function HeroStarfield({ className, starCount = 260 }: HeroStarfieldProps) {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const wrapRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        const wrap = wrapRef.current;
        if (!canvas || !wrap) return;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        let width = 0;
        let height = 0;
        let stars: Star[] = [];
        let rafId = 0;
        let scrollFade = 1;
        const mouse = { x: -9999, y: -9999 };

        const resize = () => {
            width = canvas.width = wrap.offsetWidth;
            height = canvas.height = wrap.offsetHeight;
            stars = Array.from({ length: starCount }, () => {
                const x = Math.random() * width;
                const y = Math.random() * height;
                const bright = Math.random() < 0.06;
                return {
                    x,
                    y,
                    ox: x,
                    oy: y,
                    vx: 0,
                    vy: 0,
                    r: bright ? Math.random() * 0.9 + 1.3 : Math.random() * 1.1 + 0.3,
                    baseAlpha: bright
                        ? Math.random() * 0.25 + 0.75
                        : Math.random() * 0.5 + 0.2,
                    twinkleSpeed: Math.random() * 0.018 + 0.004,
                    twinklePhase: Math.random() * Math.PI * 2,
                    bright,
                    tint: TINTS[Math.floor(Math.random() * TINTS.length)],
                };
            });
        };

        const onMouseMove = (e: MouseEvent) => {
            const rect = wrap.getBoundingClientRect();
            mouse.x = e.clientX - rect.left;
            mouse.y = e.clientY - rect.top;
        };

        const onMouseLeave = () => {
            mouse.x = -9999;
            mouse.y = -9999;
        };

        const onScroll = () => {
            const rect = wrap.getBoundingClientRect();
            const progress = Math.min(Math.max(-rect.top / (rect.height * 0.8), 0), 1);
            scrollFade = 1 - progress;
        };

        const tick = (t: number) => {
            ctx.clearRect(0, 0, width, height);

            for (const s of stars) {
                const dx = s.x - mouse.x;
                const dy = s.y - mouse.y;
                const dist = Math.sqrt(dx * dx + dy * dy) || 0.001;

                if (dist < REPEL_RADIUS) {
                    const force = ((1 - dist / REPEL_RADIUS) * REPEL_STRENGTH) / dist;
                    s.vx += dx * force * 0.0009;
                    s.vy += dy * force * 0.0009;
                }

                s.vx += (s.ox - s.x) * SPRING;
                s.vy += (s.oy - s.y) * SPRING;
                s.vx *= FRICTION;
                s.vy *= FRICTION;
                s.x += s.vx;
                s.y += s.vy;

                const twinkle = 0.5 + 0.5 * Math.sin(t * s.twinkleSpeed + s.twinklePhase);
                const alpha = s.baseAlpha * (0.75 + 0.25 * twinkle) * scrollFade;

                if (s.bright) {
                    // soft halo
                    const glow = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r * 6);
                    glow.addColorStop(0, `rgba(${s.tint},${alpha * 0.5})`);
                    glow.addColorStop(1, `rgba(${s.tint},0)`);
                    ctx.beginPath();
                    ctx.fillStyle = glow;
                    ctx.arc(s.x, s.y, s.r * 6, 0, Math.PI * 2);
                    ctx.fill();
                }

                ctx.beginPath();
                ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(${s.tint},${alpha})`;
                ctx.fill();
            }

            rafId = requestAnimationFrame(tick);
        };

        resize();
        window.addEventListener("resize", resize);
        window.addEventListener("mousemove", onMouseMove);
        window.addEventListener("mouseleave", onMouseLeave);
        window.addEventListener("scroll", onScroll, { passive: true });
        rafId = requestAnimationFrame(tick);

        return () => {
            cancelAnimationFrame(rafId);
            window.removeEventListener("resize", resize);
            window.removeEventListener("mousemove", onMouseMove);
            window.removeEventListener("mouseleave", onMouseLeave);
            window.removeEventListener("scroll", onScroll);
        };
    }, [starCount]);

    return (
        <div ref={wrapRef} className={cn("absolute inset-0", className)}>
            <canvas ref={canvasRef} className="absolute inset-0 h-full w-full" />
        </div>
    );
}