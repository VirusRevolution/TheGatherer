import asyncio
import hashlib
import re
from uuid import uuid4
from logging import getLogger

from botocore.exceptions import ClientError

from config.config import config
import boto3
from fastapi import UploadFile

from filestore.filestore import FileStore
from model.base import AliquotId, BatchId, ExperimentId, FileId


def _safe_id(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("id may contain only letters, numbers, underscores, and hyphens")
    return value

LOG = getLogger("S3Store")

class S3Store(FileStore):
    def __init__(self) -> None:
        self.chunk_size = 8 * 1024 * 1024 # 8 megs
        self.client = boto3.client('s3', region_name=config.storage.s3.region, endpoint_url=config.storage.s3.endpoint_url, aws_access_key_id=config.storage.s3.key_id, aws_secret_access_key=config.storage.s3.secret)


    async def store(self, file: UploadFile, batch_id: BatchId, aliquot_id: AliquotId | None, experiment_id: ExperimentId | None) -> FileId:
        uuid = str(uuid4())
        bucket = f"{batch_id.lower()}.001"
        try:
            self.client.create_bucket(Bucket=bucket)
        except ClientError as e:
            if e.response['Error']['Code'] != "BucketAlreadyOwnedByYou":
                raise
        await file.seek(0)

        # Run blocking boto3 operations in worker threads.
        response = await asyncio.to_thread(self.client.create_multipart_upload, Bucket=bucket, Key=uuid,)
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
                result = await asyncio.to_thread(self.client.upload_part, Bucket=bucket, Key=uuid, UploadId=upload_id, PartNumber=part_number, Body=chunk,)
                parts.append({ "PartNumber": part_number, "ETag": result["ETag"], })
                part_number += 1

            hash = digest.hexdigest()
            if not parts:
                # S3 multipart uploads cannot complete with zero parts.
                await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=uuid, UploadId=upload_id,)
                await asyncio.to_thread(self.client.put_object, Bucket=bucket, Key=hash, Body=b"",)
            else:
                await asyncio.to_thread(self.client.complete_multipart_upload, Bucket=bucket, Key=uuid, UploadId=upload_id, MultipartUpload={"Parts": parts},)


        except Exception as e:
            LOG.error(f"Failed to upload {uuid} to {bucket}: {e}")
            await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=uuid, UploadId=upload_id,)
            raise

        # originally, i planned to rename from uuid → hash after upload.
        # But S3 does not support direct renaming; the only option would be a copy+delete, which is too time-consuming.
        # thus, just return the uuid as the identifier.
        return uuid
