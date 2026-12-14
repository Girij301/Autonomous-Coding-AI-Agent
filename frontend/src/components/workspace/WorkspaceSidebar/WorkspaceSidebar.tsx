import {
  FolderOpen,
  History,
  ListTodo,
  MessageSquare,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
} from "lucide-react";

import { useNavigate } from "react-router-dom";

import { useWorkspaceStore } from "@/store";

import { Explorer } from "../Explorer";

import { workspaceSidebarVariants } from "./workspaceSidebarVariants";

function SidebarButton({
  active,
  disabled = false,
  icon,
  label,
  onClick,
  collapsed = false,
}: {
  active: boolean;
  disabled?: boolean;
  icon: React.ReactNode;
  label: string;
  onClick?: () => void;
  collapsed?: boolean;
}) {
  return (
    <button
      title={disabled ? `${label} (Coming Soon)` : label}
      disabled={disabled}
      onClick={onClick}
      className={`
        group
        flex
        w-full
        items-center
        rounded-xl
        border
        transition-all
        duration-200
        ${collapsed ? "justify-center px-0 py-3" : "gap-3 px-3 py-3"}
        ${active
          ? "border-cyan-500/20 bg-cyan-500/10 text-cyan-300 shadow-[0_0_12px_rgba(34,211,238,0.08)]"
          : disabled
            ? "cursor-not-allowed border-transparent text-white/30 opacity-50"
            : "border-transparent text-white/60 hover:border-white/10 hover:bg-white/5 hover:text-white"
        }
      `}
    >
      <div
        className={`
          flex
          h-8
          w-8
          items-center
          justify-center
          rounded-lg
          ${active ? "bg-cyan-500/15" : "bg-white/5 group-hover:bg-white/10"}
        `}
      >
        {icon}
      </div>

      {!collapsed && (
        <>
          <span className="flex-1 text-left text-sm font-medium">{label}</span>

          {!disabled && active && (
            <div className="h-2 w-2 rounded-full bg-cyan-400" />
          )}
        </>
      )}
    </button>
  );
}

export function WorkspaceSidebar() {
  const { layout, setSelectedView, toggleSidebar } = useWorkspaceStore();
  const navigate = useNavigate();

  const collapsed = layout.sidebarCollapsed;

  function handleNewChat() {
    const newId = crypto.randomUUID();
    navigate(`/workspace/${newId}`);
  }

  return (
    <aside
      className={`
        ${workspaceSidebarVariants({ collapsed })}
        flex
        h-full
        min-h-0
        flex-col
      `}
    >
      {/* Header */}
      <div className={`mb-8 shrink-0 ${collapsed ? "flex justify-center" : ""}`}>
        {collapsed ? (
          <button
            title="Expand Sidebar"
            onClick={toggleSidebar}
            className="
              rounded-xl
              border
              border-white/10
              bg-white/5
              p-2
              text-white/60
              transition-all
              duration-200
              hover:bg-white/10
              hover:text-white
            "
          >
            <PanelLeftOpen className="h-4 w-4" />
          </button>
        ) : (
          <>
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-white">
                Workspace Navigation
              </h2>

              <button
                title="Collapse Sidebar"
                onClick={toggleSidebar}
                className="
                  rounded-xl
                  border
                  border-white/10
                  bg-white/5
                  p-2
                  text-white/60
                  transition-all
                  duration-200
                  hover:bg-white/10
                  hover:text-white
                "
              >
                <PanelLeftClose className="h-4 w-4" />
              </button>
            </div>

            <div className="mt-5 border-b border-white/10" />
          </>
        )}
      </div>
      
      {/*NewChat*/}
      <button
        type="button"
        onClick={handleNewChat}
        title="New Chat"
        className={`
          mb-3
          flex
          w-full
          shrink-0
          items-center
          rounded-xl
          border
          border-cyan-500/20
          bg-cyan-500/10
          text-cyan-300
          transition-all
          duration-200
          hover:border-cyan-500/40
          hover:bg-cyan-500/20
          ${collapsed ? "justify-center px-0 py-3" : "gap-3 px-3 py-3"}
        `}
      >
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyan-500/15">
          <Plus className="h-4 w-4" />
        </div>

        {!collapsed && (
          <span className="flex-1 text-left text-sm font-medium">New Chat</span>
        )}
      </button>

      {/* Navigation */}
      <div
        className={`
          min-h-0
          flex-1
          overflow-y-auto
          ${collapsed ? "flex flex-col items-center gap-3" : "space-y-3 pr-1"}
        `}
      >
        <SidebarButton
          collapsed={collapsed}
          active={layout.selectedView === "chat"}
          icon={<MessageSquare className="h-4 w-4" />}
          label="Chat"
          onClick={() => setSelectedView("chat")}
        />

        <SidebarButton
          collapsed={collapsed}
          active={layout.selectedView === "workspace"}
          icon={<FolderOpen className="h-4 w-4" />}
          label="Workspace"
          onClick={() => setSelectedView("workspace")}
        />

        <SidebarButton
          collapsed={collapsed}
          active={layout.selectedView === "planner"}
          icon={<ListTodo className="h-4 w-4" />}
          label="Planner"
          onClick={() => setSelectedView("planner")}
        />

        {!collapsed && (
          <>
            <div className="my-4 border-t border-white/10" />

            <div className="h-80">
              <Explorer />
            </div>
          </>
        )}
        <SidebarButton
          collapsed={collapsed}
          active={layout.selectedView === "history"}
          icon={<History className="h-4 w-4" />}
          label="History"
          onClick={() => setSelectedView("history")}
        />
      </div>

      {/* Footer */}
      {!collapsed && (
        <div className="mt-4 shrink-0 rounded-2xl border border-white/10 bg-black/20 p-4">
          <div className="flex items-center gap-2">
            <div className="h-2 w-2 rounded-full bg-emerald-400" />
            <p className="text-xs font-medium text-white/70">Workspace Ready</p>
          </div>

          <p className="mt-3 text-xs leading-6 text-white/45">
            Editor, Terminal and History will become available in upcoming
            Increments
          </p>
        </div>
      )}
    </aside>
  );
}