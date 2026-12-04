from pydantic import BaseModel


class Project(BaseModel):
    name  : str
    paths : list[str]