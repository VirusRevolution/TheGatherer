from database.constants import not_implemented
from datetime           import datetime
from model.base         import File, FileId, Storage, UserId


class FileDB:

    def store(self, storage: Storage, name: str, description: str, uploader: UserId, date: datetime | None, size: int | None = None) -> File:
        not_implemented()

    def get_files(self, file_ids: list[FileId]) -> list[File]:
        not_implemented()