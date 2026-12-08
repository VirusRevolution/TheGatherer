from pydantic import BaseModel

from model.top_levels import Batch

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
    batch : Batch

class SessionRequest(BaseModel):
    email: str

class UserUpdateRequest(BaseModel):
    email: str
    name: str