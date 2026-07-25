import { api } from "@/services/api";

import type {
  ListDirectoryRequest,
  ListDirectoryResponse,
  ReadFileResponse,
  WorkspaceResponse,
} from "./types";

export class WorkspaceService {
  static async listDirectory(
    payload: ListDirectoryRequest = {},
  ): Promise<WorkspaceResponse<ListDirectoryResponse>> {
    const response = await api.post<WorkspaceResponse<ListDirectoryResponse>>(
      "/files/list",
      payload,
    );

    return response.data;
  }

  static async readFile(
    path: string,
  ): Promise<WorkspaceResponse<ReadFileResponse>> {
    const response = await api.post<WorkspaceResponse<ReadFileResponse>>(
      "/files/read",
      {
        path,
      },
    );

    return response.data;
  }

  static async deleteFile(
    path: string,
  ): Promise<WorkspaceResponse<{ path: string }>> {
    const response = await api.post<WorkspaceResponse<{ path: string }>>(
      "/files/delete",
      { path },
    );

    return response.data;
  }

  static async downloadExecutionZip(executionId: number): Promise<void> {
    const response = await api.get(
      `/files/generated/${executionId}/download-zip`,
      { responseType: "blob" },
    );

    const url = window.URL.createObjectURL(new Blob([response.data]));

    const contentDisposition = response.headers["content-disposition"];
    let filename = `execution_${executionId}_files.zip`;

    if (contentDisposition) {
      const match = contentDisposition.match(/filename=([^;]+)/);
      if (match?.[1]) {
        filename = match[1].trim().replace(/["']/g, "");
      }
    }

    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", filename);

    document.body.appendChild(link);
    link.click();
    link.remove();

    window.URL.revokeObjectURL(url);
  }
}
