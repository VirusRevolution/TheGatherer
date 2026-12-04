from fastapi          import APIRouter, Depends, HTTPException, status

from constants.misc import GET
from database.top_level_api import TopLevelDB
from model.user import SessionData
from session.manager  import SessionManager
from typing           import Annotated

class BatchApi(APIRouter):


    def __init__(self, session_manager: SessionManager, top_levels: TopLevelDB):
        super().__init__()
        self._top_levels = top_levels

        async def list_batches(session: Annotated[SessionData, Depends(session_manager)]):
            self._check_allowed('list_batches', session) # TODO: any user is allowed to view batches
            return self._top_levels.list_batches()


        self.add_api_route("",            list_batches,     methods=[GET])
