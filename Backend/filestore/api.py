
import json
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, Depends

import model.base
from model.user import SessionData
from session.manager           import SessionManager
from database.top_level_api import TopLevelDB
from model.base import BatchId, AliquotId, ExperimentId, FileId
from database.file_api import FileDB
from filestore.filestore import FileStore


class FileApi(APIRouter):
    def __init__(self, session_manager: SessionManager, file_db: FileDB, top_level_db: TopLevelDB, store: FileStore) -> None:
        super().__init__()
        self.file_db = file_db
        self.store = store
        self.top_level_db = top_level_db

        async def upload_file(session: Annotated[SessionData, Depends(session_manager)], file: Annotated[UploadFile, File()], description: Annotated[str, Form()], context: Annotated[str, Form()] = "{}") -> FileId:
            try:
                batch_id, aliquot_id, experiment_id = self.process_context(json.loads(context))
                if not batch_id:
                    raise HTTPException(status_code=400, detail="Failed to derive batch_id from context")
                fileId = await self.store.store(file, batch_id, aliquot_id, experiment_id)

                file = self.file_db.store(model.base.File(id=fileId, name=file.filename, description=description, date=None, uploader=session.user.id))

                if 'infection_sample' in context:
                    infection_sample = context['infection_sample']
                    

                return file.id
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid context JSON")
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

        self.add_api_route("", upload_file, methods=["POST"], )

    def process_context(self, context: dict) -> tuple[BatchId | None, AliquotId | None, ExperimentId | None]:
        batch_id: BatchId | None = None
        aliquot_id: AliquotId | None = None
        experiment_id: ExperimentId | None = None
        if 'experiment' in context:
            experiment_id = context['experiment']
            experiment = self.top_level_db.get_experiment(experiment_id)
            if not experiment:
                raise HTTPException(status_code=404, detail=f"Experiment {experiment_id} not found")
            batch_id = experiment.batch
        return batch_id, aliquot_id, experiment_id