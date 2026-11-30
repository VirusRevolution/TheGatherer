from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from database.user_db import UserDB
from model.user import SessionData

bearer = HTTPBearer()

class SessionManager:
    def __init__(self, user_db: UserDB):
        self.user_db = user_db

    def create_otp_for(self, email: str):
        return self.user_db.create_otp_for(email)

    def create_session(self, otp: str) -> SessionData:
        user = self.user_db.get_user_by_otp(otp)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid one time password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        session_id = self.user_db.create_session_for(user)
        return SessionData(session_id=session_id, user=user)

    def __call__(self, credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> SessionData:
        # Adapt this to your database API.
        session_id = credentials.credentials
        user = self.user_db.get_session(session_id)

        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key", headers={"WWW-Authenticate": "Bearer"})

        return user