from pydantic import BaseModel


class Project(BaseModel):
    name        : str
    permissions : list[str]