import hashlib

import boto3
from app.core.config import settings
from botocore.client import Config


class StorageService:
    """
    S3-compatible storage abstraction. Works with Cloudflare R2,
    AWS S3, or MinIO — only STORAGE_ENDPOINT_URL changes.
    """

    def __init__(self):
        self.bucket = settings.STORAGE_BUCKET_NAME
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.STORAGE_ENDPOINT_URL,
            aws_access_key_id=settings.STORAGE_ACCESS_KEY,
            aws_secret_access_key=settings.STORAGE_SECRET_KEY,
            config=Config(signature_version="s3v4"),
            region_name=settings.STORAGE_REGION,
        )

    def upload(self, key: str, data: bytes, content_type: str | None = None) -> str:
        extra_args = {"ContentType": content_type} if content_type else {}
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data, **extra_args)
        return key

    def download(self, key: str) -> bytes:
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def generate_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )

    def delete(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=key)

    @staticmethod
    def compute_checksum(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    @staticmethod
    def build_key(user_id: int, execution_id: int | None, filename: str) -> str:
        if execution_id:
            return f"users/{user_id}/executions/{execution_id}/{filename}"
        return f"users/{user_id}/misc/{filename}"


storage_service = StorageService()
