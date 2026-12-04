from fastapi          import APIRouter, Depends, HTTPException, status
from constants.misc   import POST

from database.user_api import UserDB
from model.requests   import UserUpdateRequest
from model.user       import SessionData
from session.manager  import SessionManager
from typing           import Annotated

class UserAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, user_db: UserDB):
        super().__init__()
        self._session_manager = session_manager
        self._user_db = user_db

        def update_profile(
            req: UserUpdateRequest,
            session: Annotated[SessionData, Depends(self._session_manager)],
        ) -> None:
            self.update_user(req, session)

        self.add_api_route(
            "/update",
            endpoint=update_profile,
            methods=[POST],
            status_code=status.HTTP_204_NO_CONTENT,
        )

    def update_user(self, req: UserUpdateRequest, session: SessionData) -> None:
        self._user_db.update(session.user.email, req.email, req.name)