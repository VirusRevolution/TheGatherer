from pydantic import BaseModel

"""
we collect fastapi request types here
"""

class AddPermissionRequest(BaseModel):
    project: str
    permission: str

class DeletePermissionRequest(BaseModel):
    project: str
    permission: str


class SessionRequest(BaseModel):
    email: str