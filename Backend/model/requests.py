from model.base import UserId
from pydantic   import BaseModel

"""
we collect fastapi request types here
"""

class AddPermissionRequest(BaseModel):
    project: str
    permission: str

class AddUserRequest(BaseModel):
    id: UserId
    name: str

class DeletePermissionRequest(BaseModel):
    project: str
    permission: str

class SessionRequest(BaseModel):
    email: UserId

class UserUpdateRequest(BaseModel):
    id: UserId
    name: str
