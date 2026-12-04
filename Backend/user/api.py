from fastapi          import APIRouter, Depends, HTTPException, status

from database.user_api import UserDB
from session.manager  import SessionManager

class UserAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, user_db: UserDB):
        super().__init__()
        self._session_manager = session_manager