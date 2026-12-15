import asyncio, boto3, hashlib, re
from botocore.exceptions import ClientError
from config.config       import config
from fastapi             import UploadFile
from filestore.filestore import FileStore
from logging             import getLogger
from model.base          import BatchId, Storage, S3, StorageLocation
from pathlib             import Path


def _safe_id(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("id may contain only letters, numbers, underscores, and hyphens")
    return value

LOG = getLogger("S3Store")

class S3Store(FileStore):
    def __init__(self) -> None:
        self.chunk_size = 8 * 1024 * 1024 # 8 megs
        self.client = boto3.client('s3', region_name=config.storage.s3.region, endpoint_url=config.storage.s3.endpoint_url, aws_access_key_id=config.storage.s3.key_id, aws_secret_access_key=config.storage.s3.secret)

    @staticmethod
    def _normalize(name: str):
        return re.sub(r'[^a-z0-9.-]', '-', name.lower())

    async def store(self, file: UploadFile, batch_id: BatchId, relative_file_path: Path) -> Storage:
        bucket = f"{self._normalize(batch_id)}.001"
        try:
            self.client.create_bucket(Bucket=bucket)
        except ClientError as e:
            if e.response['Error']['Code'] != "BucketAlreadyOwnedByYou":
                raise
        await file.seek(0)

        key = str(relative_file_path)

        # Run blocking boto3 operations in worker threads.
        response = await asyncio.to_thread(self.client.create_multipart_upload, Bucket=bucket, Key=key,)
        upload_id = response["UploadId"]
        parts = []
        digest = hashlib.sha256()
        part_number = 1

        try:
            while True:
                chunk = await file.read(self.chunk_size)
                if not chunk:
                    break

                digest.update(chunk)
                result = await asyncio.to_thread(self.client.upload_part, Bucket=bucket, Key=key, UploadId=upload_id, PartNumber=part_number, Body=chunk,)
                parts.append({ "PartNumber": part_number, "ETag": result["ETag"], })
                part_number += 1

            hash = digest.hexdigest()
            if not parts:
                # S3 multipart uploads cannot complete with zero parts.
                await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id,)
                await asyncio.to_thread(self.client.put_object, Bucket=bucket, Key=hash, Body=b"",)
            else:
                await asyncio.to_thread(self.client.complete_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id, MultipartUpload={"Parts": parts},)


        except Exception as e:
            LOG.error(f"Failed to upload {relative_file_path.name} to {bucket}: {e}")
            await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id,)
            raise

        # originally, i planned to rename from uuid → hash after upload.
        # But S3 does not support direct renaming; the only option would be a copy+delete, which is too time-consuming.
        # thus, just return the uuid as the identifier.
        return Storage(id=hash, location=S3(bucket=bucket, path=str(relative_file_path)))

    async def remove(self, file: StorageLocation):
        if not isinstance(file, S3):
            raise TypeError("Expected file to be instance of S3!")
        await asyncio.to_thread(self.client.delete_object, Bucket=file.bucket, Key=file.path)