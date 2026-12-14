from database.constants import not_implemented
from model.base import File, FileId


class FileDB:

    def store(self, file: File) -> File:
        not_implemented()

    def get_files(self, file_ids: list[FileId]) -> list[File]:
        not_implemented()