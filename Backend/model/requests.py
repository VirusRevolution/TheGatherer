from model.base import UserId
from pydantic   import BaseModel

"""
we collect fastapi request types here
"""

class AddPermissionRequest(BaseModel):
    project: str
    permission: str

class DeletePermissionRequest(BaseModel):
    project: str
    permission: str

class NewBatchRequest(BaseModel):
    id: str
    virus: str
    responsible_person: UserId

class SessionRequest(BaseModel):
    email: str

class UserUpdateRequest(BaseModel):
    email: str
    name: str