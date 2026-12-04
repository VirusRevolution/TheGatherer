from pydantic import BaseModel

"""
we collect fastapi request types here
"""

class CreateProjectRequest(BaseModel):
    name: str
    path1: str

class SessionRequest(BaseModel):
    email: str