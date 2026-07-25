import os
import io
import zipfile

from app.auth.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.execution_repository import ExecutionRepository
from app.repositories.file_repository import FileRepository
from app.schemas.common import ToolResponse
from app.schemas.file_schemas import (
    AppendFileRequest,
    CreateDirectoryRequest,
    CreateFileRequest,
    DeleteFileRequest,
    ExistsRequest,
    FileDownloadResponse,
    GeneratedFileOut,
    ListDirectoryRequest,
    ReadFileRequest,
    WriteFileRequest,
)
from app.services.file_service import FileService
from app.services.storage_service import storage_service
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

router = APIRouter(prefix="/files", tags=["File Tools"])

service = FileService()


@router.post("/create", response_model=ToolResponse)
def create_file(request: CreateFileRequest):
    path = service.create_file(request.path, request.content)

    return ToolResponse(
        success=True,
        message="File created successfully.",
        data={"path": str(path)},
    )


@router.post("/read", response_model=ToolResponse)
def read_file(
    request: ReadFileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exec_repo = ExecutionRepository(db)
    top_level_folder = request.path.strip("/").split("/")[0]
    execution = exec_repo.get_by_workspace_path_for_user(
        top_level_folder, current_user.id
    )

    if execution is None:
        raise HTTPException(status_code=403, detail="Access denied to this path.")

    content = service.read_file(request.path)

    return ToolResponse(
        success=True,
        message="File read successfully.",
        data={"content": content},
    )


@router.post("/write", response_model=ToolResponse)
def write_file(request: WriteFileRequest):

    path = service.write_file(
        request.path,
        request.content,
    )

    return ToolResponse(
        success=True,
        message="File written successfully.",
        data={"path": str(path)},
    )


@router.post("/append", response_model=ToolResponse)
def append_file(request: AppendFileRequest):

    path = service.append_file(
        request.path,
        request.content,
    )

    return ToolResponse(
        success=True,
        message="Content appended successfully.",
        data={"path": str(path)},
    )


@router.post("/delete", response_model=ToolResponse)
def delete_file(
    request: DeleteFileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exec_repo = ExecutionRepository(db)
    top_level_folder = request.path.strip("/").split("/")[0]
    execution = exec_repo.get_by_workspace_path_for_user(
        top_level_folder, current_user.id
    )

    if execution is None:
        raise HTTPException(status_code=403, detail="Access denied to this path.")

    try:
        path = service.delete_file(request.path)
    except IsADirectoryError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    return ToolResponse(
        success=True,
        message="File deleted successfully.",
        data={"path": str(path)},
    )


@router.post("/mkdir", response_model=ToolResponse)
def create_directory(request: CreateDirectoryRequest):

    path = service.create_directory(request.path)

    return ToolResponse(
        success=True,
        message="Directory created successfully.",
        data={"path": str(path)},
    )


@router.post("/list", response_model=ToolResponse)
def list_directory(
    request: ListDirectoryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exec_repo = ExecutionRepository(db)

    # Root request: return only this user's own execution folders
    if not request.path or request.path.strip("/") == "":
        owned_paths = exec_repo.list_workspace_paths_by_user(current_user.id)
        items = [{"name": p, "type": "directory", "path": p} for p in owned_paths]
        return ToolResponse(
            success=True,
            message="Directory listed successfully.",
            data={"items": items},
        )

    # Specific path: must be inside one of this user's own execution folders
    top_level_folder = request.path.strip("/").split("/")[0]
    execution = exec_repo.get_by_workspace_path_for_user(
        top_level_folder, current_user.id
    )

    if execution is None:
        raise HTTPException(status_code=403, detail="Access denied to this path.")

    items = service.list_directory(request.path)

    return ToolResponse(
        success=True,
        message="Directory listed successfully.",
        data={"items": items},
    )


@router.post("/exists", response_model=ToolResponse)
def exists(request: ExistsRequest):
    return ToolResponse(
        success=True,
        message="Path check completed.",
        data={"exists": service.exists(request.path)},
    )


@router.get("/generated/{execution_id}", response_model=list[GeneratedFileOut])
def list_generated_files(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exec_repo = ExecutionRepository(db)
    execution = exec_repo.get_by_id_for_user(execution_id, current_user.id)

    if execution is None:
        raise HTTPException(status_code=404, detail="Execution not found.")

    repo = FileRepository(db)
    return repo.list_by_execution(execution_id)


@router.get("/generated/download/{file_id}", response_model=FileDownloadResponse)
def download_generated_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    repo = FileRepository(db)
    file_record = repo.get_by_id(file_id)

    if not file_record:
        raise HTTPException(
            status_code=404, detail=f"File with id {file_id} not found."
        )

    exec_repo = ExecutionRepository(db)
    execution = exec_repo.get_by_id_for_user(file_record.execution_id, current_user.id)

    if execution is None:
        raise HTTPException(status_code=404, detail="File not found.")

    url = storage_service.generate_presigned_url(
        file_record.storage_key, expires_in=3600
    )

    return FileDownloadResponse(
        download_url=url,
        filename=file_record.filename,
        expires_in=3600,
    )


@router.get("/generated/{execution_id}/download-zip")
def download_generated_files_zip(
    execution_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exec_repo = ExecutionRepository(db)
    execution = exec_repo.get_by_id_for_user(execution_id, current_user.id)

    if execution is None:
        raise HTTPException(status_code=404, detail="Execution not found.")

    repo = FileRepository(db)
    files = repo.list_by_execution(execution_id)

    if not files:
        raise HTTPException(
            status_code=404, detail="No generated files found for this execution."
        )

    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_record in files:
            data = storage_service.download(file_record.storage_key)
            zip_file.writestr(file_record.filename, data)

    zip_buffer.seek(0)

    zip_filename = (
        os.path.basename(execution.workspace_path.rstrip("/\\"))
        if execution.workspace_path
        else f"execution_{execution_id}"
    )

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={zip_filename}.zip"},
    )
