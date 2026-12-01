from datetime   import datetime
from model.base import CreationTime
from model.user import User
from pydantic   import BaseModel


class Batch(BaseModel):
    id: str
    virus: str
    creation_time: CreationTime
    responsible_person: User

class Aliquot(BaseModel):
    id: str
    batch: Batch
    creation_time: CreationTime

class Experiment(BaseModel):
    id: str
    title: str
    description: str
    responsible_person: User
    date: datetime