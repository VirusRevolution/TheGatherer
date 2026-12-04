from pydantic import BaseModel

"""
we collect fastapi request types here
"""

class AddPermissionRequest(BaseModel):
    name: str
    permission: str

class SessionRequest(BaseModel):
    email: str