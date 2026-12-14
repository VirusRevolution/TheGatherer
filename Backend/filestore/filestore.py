from fastapi import UploadFile
from model.base import BatchId, AliquotId, ExperimentId, FileId


class FileStore:
    async def store(self, file: UploadFile, batch_id: BatchId, aliquot_id: AliquotId | None, experiment_id: ExperimentId | None) -> FileId:
        """Store the upload and return its lowercase SHA-256 hex digest."""
        pass
