import { useMemo } from "react";

import type {
  WorkspaceItem,
} from "@/services/workspace";

import {
  ExplorerNode,
} from "./ExplorerNode";


interface ExplorerTreeProps {
  items: WorkspaceItem[];
}


function sortItems(items: WorkspaceItem[]): WorkspaceItem[] {
  return [...items].sort((a, b) => {
    if (a.type !== b.type) {
      return a.type === "directory" ? -1 : 1;
    }

    return a.name.localeCompare(b.name, undefined, {
      numeric: true,
      sensitivity: "base",
    });
  });
}


export function ExplorerTree({
  items,
}: ExplorerTreeProps) {

  const sortedItems = useMemo(
    () => sortItems(items),
    [items],
  );

  return (
    <div className="space-y-1">
      {sortedItems.map((item) => (
        <ExplorerNode
          key={item.path}
          item={item}
        />
      ))}
    </div>
  );
}