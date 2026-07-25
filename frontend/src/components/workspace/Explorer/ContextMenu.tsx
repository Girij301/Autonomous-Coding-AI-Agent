import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";

interface ContextMenuProps {
    x: number;
    y: number;
    onClose: () => void;
    children: React.ReactNode;
}

export function ContextMenu({ x, y, onClose, children }: ContextMenuProps) {
    const ref = useRef<HTMLDivElement>(null);

    useEffect(() => {
        function handleClickOutside(e: MouseEvent) {
            if (ref.current && !ref.current.contains(e.target as Node)) {
                onClose();
            }
        }

        function handleEscape(e: KeyboardEvent) {
            if (e.key === "Escape") onClose();
        }

        document.addEventListener("mousedown", handleClickOutside);
        document.addEventListener("keydown", handleEscape);

        return () => {
            document.removeEventListener("mousedown", handleClickOutside);
            document.removeEventListener("keydown", handleEscape);
        };
    }, [onClose]);

    return createPortal(
        <div
            ref={ref}
            style={{ position: "fixed", top: y, left: x, zIndex: 9999 }}
            className="
            min-w-[160px]
            rounded-xl
            border
            border-white/10
            bg-neutral-900
            py-1.5
            shadow-2xl
            shadow-black/50
        "
        >
            {children}
        </div>,
        document.body,
    );
}

interface ContextMenuItemProps {
    onClick: () => void;
    danger?: boolean;
    children: React.ReactNode;
}

export function ContextMenuItem({ onClick, danger, children }: ContextMenuItemProps) {
    return (
        <button
            type="button"
            onClick={onClick}
            className={`
            flex
            w-full
            items-center
            gap-2
            px-3
            py-2
            text-left
            text-sm
            transition
            ${danger ? "text-red-400 hover:bg-red-500/10" : "text-white/80 hover:bg-white/5"}
        `}
        >
            {children}
        </button>
    );
}