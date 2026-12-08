from datetime   import datetime
from model.base import CreationTime, UserId
from model.user import User
from pydantic   import BaseModel

# https://vj.srsoftware.de/wiki/CRC%20Data%20formats%3A%20Top%20levels/view

class Batch(BaseModel):
    id: str
    virus: str
    creation_time: CreationTime
    responsible_person: UserId

class Aliquot(BaseModel):
    id: str
    batch_id: str
    creation_time: CreationTime
    responsible_person: UserId

class Experiment(BaseModel):
    id: str
    name: str
    description: str
    responsible_person: UserId
    date: datetime