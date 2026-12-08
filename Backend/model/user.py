from datetime   import datetime, timedelta
from pydantic   import BaseModel
from model.base import UserId

SESSION_DURATION = timedelta(minutes=30) # todo: make configurable


class OneTimePassword(BaseModel):
    token: str
    expires: datetime
    email : UserId

class User(BaseModel):
    email: UserId
    name: str
    projects: list[str]
    is_admin: bool

    def id(self) -> UserId:
        return self.email

class SessionData(BaseModel):
    session_id : str
    expiration : datetime = datetime.now() + SESSION_DURATION
    user: User

    def extend(self):
        self.expiration = datetime.now() + SESSION_DURATION
        return self