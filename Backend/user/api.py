from fastapi          import APIRouter, Depends, HTTPException, status
from session.manager  import SessionManager

class UserAPI(APIRouter):
    def __init__(self, session_manager: SessionManager):
        super().__init__()
        self._session_manager = session_manager