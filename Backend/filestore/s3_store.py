import asyncio
import hashlib
import re
import uuid

from botocore.exceptions import ClientError

from config.config import config
import boto3
from fastapi import UploadFile

from filestore.filestore import FileStore
from model.base import AliquotId, BatchId, ExperimentId

def _safe_id(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("id may contain only letters, numbers, underscores, and hyphens")
    return value


class S3Store(FileStore):
    def __init__(self) -> None:
        self.chunk_size = 8 * 1024 * 1024 # 8 megs
        self.client = boto3.client('s3', region_name=config.storage.s3.region, endpoint_url=config.storage.s3.endpoint_url, aws_access_key_id=config.storage.s3.key_id, aws_secret_access_key=config.storage.s3.secret)


    async def store(self, file: UploadFile, batch_id: BatchId, aliquot_id: AliquotId | None, experiment_id: ExperimentId | None) -> str:
        key = str(uuid.uuid4())
        bucket = f"{batch_id.lower()}.001"
        try:
            self.client.create_bucket(Bucket=bucket)
        except ClientError as e:
            if e.response['Error']['Code'] != "BucketAlreadyOwnedByYou":
                raise
        await file.seek(0)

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

            if not parts:
                # S3 multipart uploads cannot complete with zero parts.
                await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id,)
                await asyncio.to_thread(self.client.put_object, Bucket=bucket, Key=key, Body=b"",)
            else:
                await asyncio.to_thread(self.client.complete_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id, MultipartUpload={"Parts": parts},)

            hash = digest.hexdigest()

        except Exception:
            await asyncio.to_thread(self.client.abort_multipart_upload, Bucket=bucket, Key=key, UploadId=upload_id,)
            raise

        return hash
