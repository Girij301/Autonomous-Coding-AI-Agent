import io
import zipfile
from fastapi import APIRouter, HTTPException

from app.schemas.common import ToolResponse
from app.schemas.file_schemas import (
    AppendFileRequest,
    CreateDirectoryRequest,
    CreateFileRequest,
    DeleteFileRequest,
    ExistsRequest,
    ListDirectoryRequest,
    ReadFileRequest,
    WriteFileRequest,
)
from app.services.file_service import FileService

from app.core.database import get_db
from app.repositories.file_repository import FileRepository
from app.schemas.file_schemas import FileDownloadResponse, GeneratedFileOut
from app.services.storage_service import storage_service
from fastapi import Depends
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse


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
def read_file(request: ReadFileRequest):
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
def delete_file(request: DeleteFileRequest):

    path = service.delete_file(request.path)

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
def list_directory(request: ListDirectoryRequest):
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
def list_generated_files(execution_id: int, db: Session = Depends(get_db)):
    repo = FileRepository(db)
    return repo.list_by_execution(execution_id)


@router.get("/generated/download/{file_id}", response_model=FileDownloadResponse)
def download_generated_file(file_id: int, db: Session = Depends(get_db)):
    repo = FileRepository(db)
    file_record = repo.get_by_id(file_id)

    if not file_record:
        raise FileNotFoundError(f"File with id {file_id} not found.")

    url = storage_service.generate_presigned_url(file_record.storage_key, expires_in=3600)

    return FileDownloadResponse(
        download_url=url,
        filename=file_record.filename,
        expires_in=3600,
    )

@router.get("/generated/{execution_id}/download-zip")
def download_generated_files_zip(execution_id: int, db: Session = Depends(get_db)):
    repo = FileRepository(db)
    files = repo.list_by_execution(execution_id)

    if not files:
        raise HTTPException(status_code=404, detail="No generated files found for this execution.")

    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_record in files:
            data = storage_service.download(file_record.storage_key)
            zip_file.writestr(file_record.filename, data)

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename=execution_{execution_id}_files.zip"
        },
    )