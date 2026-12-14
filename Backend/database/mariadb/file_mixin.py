from database.file_api import FileDB
from model.base import File

class FileMixin(FileDB):

    def store(self, file: File) -> File:
        return file # TODO
