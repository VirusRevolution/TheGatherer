from fastapi          import APIRouter, Depends, HTTPException, status

from constants.misc import GET
from model.user import SessionData
from session.manager  import SessionManager
from typing           import Annotated

class BatchApi(APIRouter):


    def __init(self, session_manager: SessionManager):
        super().__init__()

        async def list_batches(session: Annotated[SessionData, Depends(session_manager)]):
            self._check_allowed('list_projects', session)
            return self._batch_db.list_batches()


        self.add_api_route("",            list_batches,     methods=[GET])
