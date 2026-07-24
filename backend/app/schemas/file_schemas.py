from datetime import datetime

from pydantic import BaseModel


class CreateFileRequest(BaseModel):
    path: str
    content: str = ""


class ReadFileRequest(BaseModel):
    path: str


class WriteFileRequest(BaseModel):
    path: str
    content: str


class AppendFileRequest(BaseModel):
    path: str
    content: str


class DeleteFileRequest(BaseModel):
    path: str


class CreateDirectoryRequest(BaseModel):
    path: str


class ListDirectoryRequest(BaseModel):
    path: str = ""


class ExistsRequest(BaseModel):
    path: str


class GeneratedFileOut(BaseModel):
    id: int
    filename: str
    content_type: str | None
    size_bytes: int
    created_at: datetime

    model_config = {"from_attributes": True}


class FileDownloadResponse(BaseModel):
    download_url: str
    filename: str
    expires_in: int
