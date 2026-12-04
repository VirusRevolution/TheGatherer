from database.user_api import UserDB
from fastapi          import Cookie, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from model.user       import SessionData
from typing           import Annotated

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

        return self.user_db.create_session_for(user)

    def __call__(self, session_id: Annotated[str| None, Cookie()]) -> SessionData:
        # Adapt this to your database API.
        if not session_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing session cookie",
            )
        user = self.user_db.get_session(session_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid session",
            )

        return user