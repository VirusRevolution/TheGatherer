from constants.misc         import GET, POST, PUT
from database.top_level_api import TopLevelDB
from fastapi                import APIRouter, Depends, HTTPException, status
from model.base             import Aliquot, AliquotId, Batch, BatchId, Experiment, ExperimentId
from model.errors           import MissingUserException
from model.user             import SessionData
from session.manager        import SessionManager
from typing                 import Annotated


class BatchApi(APIRouter):


    def __init__(self, session_manager: SessionManager, top_levels: TopLevelDB):
        super().__init__()
        self._top_levels = top_levels

        async def add_new_aliquot(batch_id: BatchId, aliquot: Aliquot, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create aliquots.")
            if aliquot.batch != batch_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mismatch between batch id in request path and data!")
            return self._top_levels.add_aliquot(aliquot)

        async def add_new_batch(batch: Batch, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create batches.")
            return self._top_levels.add_batch(batch)

        async def update_batch(batch_id: BatchId, batch: Batch, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can edit experiments.")
            if batch.id != batch_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Experiment ID cannot be changed.")
            if len(batch.virus) > 255:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Virus must be at most 255 characters.")
            try:
                updated = self._top_levels.update_batch(batch)
            except MissingUserException as error:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
            if updated is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found.")
            return updated

        async def add_new_experiment(batch_id: BatchId, experiment: Experiment, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create batches.")
            if experiment.batch != batch_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mismatch between batch id in request path and data!")
            return self._top_levels.add_experiment(experiment)

        async def update_experiment(batch_id: BatchId, experiment_id: ExperimentId, experiment: Experiment, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status.HTTP_403_FORBIDDEN, "Only administrators can edit techniques.")
            if experiment.id != experiment_id or experiment.batch != batch_id:
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Technique ID and parent experiment cannot be changed.")
            try:
                return self._top_levels.update_experiment(experiment)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "Technique not found in this experiment.") from error
            except MissingUserException as error:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error

        async def get_batch(batch_id: str, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.get_batch(batch_id)

        async def list_aliquots(batch_id: BatchId, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_aliquots(batch_id)

        async def list_batches(session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_batches()

        async def list_batch_experiments(batch_id: BatchId, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_experiments(batch_id)

        async def list_experiments(batch_id: BatchId, aliquot_id: AliquotId, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_experiments(batch_id, aliquot_id)

        async def search_virus(key: str, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.search_virus(key)


        self.add_api_route("", list_batches,  methods=[GET])
        self.add_api_route("", add_new_batch, methods=[POST])
        self.add_api_route("/{batch_id}", get_batch, methods=[GET])
        self.add_api_route("/{batch_id}", update_batch, methods=[POST])
        self.add_api_route("/virus/{key}", search_virus, methods=[GET])
        self.add_api_route("/{batch_id}/aliquots", list_aliquots, methods=[GET])
        self.add_api_route("/{batch_id}/aliquots", add_new_aliquot, methods=[POST])
        self.add_api_route("/{batch_id}/aliquot/{aliquot_id}/experiments", list_experiments, methods=[GET])
        self.add_api_route("/{batch_id}/experiments", list_batch_experiments, methods=[GET])
        self.add_api_route("/{batch_id}/experiments", add_new_experiment, methods=[POST])
        self.add_api_route("/{batch_id}/experiments/{experiment_id}", update_experiment, methods=[PUT])
