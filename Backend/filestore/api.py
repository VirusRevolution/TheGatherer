from typing import Annotated

from fastapi import APIRouter, HTTPException, Depends

from filestore.filestore import FileStore
from model.user import SessionData
from session.manager           import SessionManager
from database.top_level_api import TopLevelDB
from model.base import FileId, File
from database.file_api import FileDB


class FileApi(APIRouter):
    def __init__(self, session_manager: SessionManager, file_db: FileDB, top_level_db: TopLevelDB, store: FileStore) -> None:
        super().__init__()
        self.file_db = file_db
        self.store = store
        self.top_level_db = top_level_db

        def get_files(ids : list[FileId], session: Annotated[SessionData, Depends(session_manager)]) -> list[File]:
            if not ids:
                raise HTTPException(status_code=400, detail="No file IDs provided")

            files = self.file_db.get_files(ids)
            if not files:
                raise HTTPException(status_code=404, detail="Files not found")

            return files

        self.add_api_route("", get_files, methods=["POST"], )

