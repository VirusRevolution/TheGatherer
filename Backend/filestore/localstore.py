import hashlib
import uuid
from pathlib import Path

from fastapi import UploadFile

from filestore.filestore import FileStore
from model.base import AliquotId, BatchId, ExperimentId, FileId


class LocalFileStore(FileStore):
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    async def store(self, file: UploadFile, batch_id: BatchId, aliquot_id: AliquotId | None, experiment_id: ExperimentId | None) -> FileId:
        initial_name = str(uuid.uuid4())
        bucket = f"{batch_id}/001"
        path = initial_name
        if experiment_id:
            path = f"{experiment_id}/{initial_name}"
        if aliquot_id:
            path = f"{aliquot_id}/{initial_name}"
        self.root.mkdir(parents=True, exist_ok=True)
        destination = self.root / path

        digest = hashlib.sha256()
        await file.seek(0)

        # Write incrementally; the whole upload is not held in memory.
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)

        return digest.hexdigest()
