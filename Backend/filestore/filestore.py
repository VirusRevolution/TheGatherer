from fastapi    import UploadFile
from model.base import BatchId, Storage, StorageLocation
from pathlib    import Path


class FileStore:
    async def store(self, file: UploadFile, batch_id: BatchId, relative_file_path: Path) -> Storage:
        """Store the upload and return its lowercase SHA-256 hex digest."""
        pass

    async def remove(self, file: StorageLocation):
        pass
