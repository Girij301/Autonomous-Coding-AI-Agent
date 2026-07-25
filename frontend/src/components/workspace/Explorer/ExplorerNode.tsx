import {
  ChevronDown,
  ChevronRight,
  File,
  Folder,
  FolderOpen,
  Trash2,
} from "lucide-react";

import { useState } from "react";

import { useWorkspaceStore } from "@/store";

import type { WorkspaceItem } from "@/services/workspace";
import { WorkspaceService } from "@/services/workspace";

import { ContextMenu, ContextMenuItem } from "./ContextMenu";
import { ExplorerTree } from "./ExplorerTree";

interface ExplorerNodeProps {
  item: WorkspaceItem;
}

export function ExplorerNode({ item }: ExplorerNodeProps) {
  const {
    expandedFolders,
    folderChildren,
    loadFolder,
    toggleFolder,
    selectedFile,
    setSelectedFile,
    refreshExplorer,
  } = useWorkspaceStore();

  const [menuPos, setMenuPos] = useState<{ x: number; y: number } | null>(null);
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const isDirectory = item.type === "directory";
  const expanded = expandedFolders.includes(item.path);

  async function handleClick() {
    if (isDirectory) {
      if (!expanded) {
        await loadFolder(item.path);
      }
      toggleFolder(item.path);
      return;
    }

    setSelectedFile(item.path);
  }

  function handleContextMenu(e: React.MouseEvent) {
    e.preventDefault();
    setMenuPos({ x: e.clientX, y: e.clientY });
    setConfirmingDelete(false);
  }

  function closeMenu() {
    setMenuPos(null);
    setConfirmingDelete(false);
  }

  async function handleDeleteClick() {
    if (!confirmingDelete) {
      setConfirmingDelete(true);
      return;
    }

    setDeleting(true);

    try {
      await WorkspaceService.deleteFile(item.path);

      const parentPath = item.path.split("/").slice(0, -1).join("/");

      if (parentPath) {
        await loadFolder(parentPath);
      } else {
        await refreshExplorer();
      }
    } catch (error) {
      console.error("Failed to delete file", error);
    } finally {
      setDeleting(false);
      closeMenu();
    }
  }

  return (
    <div>
      <button
        type="button"
        onClick={handleClick}
        onContextMenu={handleContextMenu}
        className={`
        flex
        w-full
        items-center
        gap-2
        rounded-lg
        px-2
        py-1.5
        text-left
        text-sm
        transition

        ${selectedFile === item.path
            ? "bg-cyan-500/10 text-cyan-300"
            : "text-white/70 hover:bg-white/5 hover:text-white"
          }
      `}
      >
        {isDirectory && (
          expanded ? (
            <ChevronDown className="h-4 w-4" />
          ) : (
            <ChevronRight className="h-4 w-4" />
          )
        )}

        {isDirectory ? (
          expanded ? (
            <FolderOpen className="h-4 w-4" />
          ) : (
            <Folder className="h-4 w-4" />
          )
        ) : (
          <File className="h-4 w-4" />
        )}

        <span className="truncate">{item.name}</span>
      </button>

      {menuPos && !isDirectory && (
        <ContextMenu x={menuPos.x} y={menuPos.y} onClose={closeMenu}>
          <ContextMenuItem onClick={handleDeleteClick} danger>
            <Trash2 className="h-4 w-4" />
            {deleting
              ? "Deleting..."
              : confirmingDelete
                ? "Click again to confirm"
                : "Delete"}
          </ContextMenuItem>
        </ContextMenu>
      )}

      {isDirectory && expanded && folderChildren[item.path] && (
        <div className="ml-5 mt-1 border-l border-white/10 pl-2">
          <ExplorerTree items={folderChildren[item.path]} />
        </div>
      )}
    </div>
  );
}