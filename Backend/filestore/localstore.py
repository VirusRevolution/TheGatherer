import hashlib
from fastapi             import UploadFile
from filestore.filestore import FileStore
from model.base          import BatchId, FileSystem, Storage, StorageLocation
from pathlib             import Path



class LocalFileStore(FileStore):
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    async def store(self, file: UploadFile, batch_id: BatchId, relative_file_path: Path) -> Storage:
        absolute_file_path = self.root / relative_file_path
        directory = absolute_file_path.parent
        directory.mkdir(parents=True, exist_ok=True)

        digest = hashlib.sha256()
        await file.seek(0)

        # Write incrementally; the whole upload is not held in memory.
        with absolute_file_path.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)

        return Storage(id=digest.hexdigest(), location=FileSystem(path=str(relative_file_path)))

    async def remove(self, file: StorageLocation):
        if not isinstance(file, FileSystem):
            raise TypeError("Expected file to be instance of FileSystem!")
        # TODO: actually delete file