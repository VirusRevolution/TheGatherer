from constants.misc         import GET, POST
from database.top_level_api import TopLevelDB
from fastapi                import APIRouter, Depends, HTTPException, status
from model.requests         import NewAliquotRequest, NewBatchRequest
from model.user             import SessionData, User
from session.manager        import SessionManager
from typing                 import Annotated


class BatchApi(APIRouter):


    def __init__(self, session_manager: SessionManager, top_levels: TopLevelDB):
        super().__init__()
        self._top_levels = top_levels

        async def add_new_aliquot(batch_id: str, request: NewAliquotRequest, session: Annotated[SessionData, Depends(session_manager)]):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create aliquots.")
            return self._top_levels.add_aliquot(batch_id, request)

        async def add_new_batch(session: Annotated[SessionData, Depends(session_manager)], request: NewBatchRequest):
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create batches.")
            return self._top_levels.add_batch(request)

        async def get_batch(batch_id: str, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.get_batch(batch_id)

        async def list_aliquots(batch_id: str, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_aliquots(batch_id)

        async def list_batches(session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.list_batches()

        async def search_virus(key: str, session: Annotated[SessionData, Depends(session_manager)]):
            return self._top_levels.search_virus(key)


        self.add_api_route("", list_batches,  methods=[GET])
        self.add_api_route("", add_new_batch, methods=[POST])
        self.add_api_route("/{batch_id}", get_batch, methods=[GET])
        self.add_api_route("/virus/{key}", search_virus, methods=[GET])
        self.add_api_route("/{batch_id}/aliquots", list_aliquots, methods=[GET])
        self.add_api_route("/{batch_id}/aliquots", add_new_aliquot, methods=[POST])
