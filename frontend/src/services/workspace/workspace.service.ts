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
  ): Promise<
    WorkspaceResponse<ListDirectoryResponse>
  > {

    const response =
      await api.post<
        WorkspaceResponse<ListDirectoryResponse>
      >(
        "/files/list",
        payload,
      );


    return response.data;
  }


  static async readFile(
    path: string,
  ): Promise<
    WorkspaceResponse<ReadFileResponse>
  > {

    const response =
      await api.post<
        WorkspaceResponse<ReadFileResponse>
      >(
        "/files/read",
        {
          path,
        },
      );


    return response.data;
  }

  static async downloadExecutionZip(
    executionId: number,
  ): Promise<void> {
    const response = await api.get(
      `/files/generated/${executionId}/download-zip`,
      { responseType: "blob" },
    );

    const url = window.URL.createObjectURL(
      new Blob([response.data]),
    );

    const link = document.createElement("a");
    link.href = url;
    link.setAttribute(
      "download",
      `execution_${executionId}_files.zip`,
    );

    document.body.appendChild(link);
    link.click();
    link.remove();

    window.URL.revokeObjectURL(url);
  }
}