from logging import getLogger
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from message.messages import send_email
from config.config     import config
from constants.misc import GET, POST, COOKIE_KEY
from model.requests import SessionRequest

from model.user import SessionData
from session.manager import SessionManager

LOG = getLogger(__name__)

class SessionAPI(APIRouter):
    def __init__(self, session_manager: SessionManager):
        super().__init__()
        self._session_manager = session_manager

        async def user_info(session: Annotated[SessionData, Depends(session_manager)]):
            return self._user_info(session)

        self.add_api_route("/user",  user_info, methods=["GET"])
        self.add_api_route("/otp", endpoint=self._send_otp, methods=[POST], tags=["API", "SESSION"])
        self.add_api_route("/validate/{otp}", self._validate, methods=["GET"])

    def _send_otp(self, req: SessionRequest) -> str:
        email = req.email
        # TODO: check if user is either in config.admin_users or in the user_db
        otp = self._session_manager.create_otp_for(email)
        try:
            send_email(email,"Your login otp",f"Your login otp is {otp}. Go to {config.web.base_url}/login?otp={otp} to login.")
            return f"An email with a one-time password has been sent to {email}!"
        except Exception as e:
            detail = f"Failed to send OTP to {email}"
            LOG.warning(detail,e)
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)

    def _user_info(self, session: SessionData):
        return session.user


    def _validate(self, otp: str):
        session = self._session_manager.create_session(otp)
        return session
