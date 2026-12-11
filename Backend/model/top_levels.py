from datetime   import datetime
from model.base import AliquotId, BatchId, CreationTime, ExperimentId, UserId
from pydantic   import BaseModel

# https://vj.srsoftware.de/wiki/CRC%20Data%20formats%3A%20Top%20levels/view

class Batch(BaseModel):
    id: BatchId
    virus: str
    responsible_person: UserId
    creation_time: CreationTime | None = None

class Aliquot(BaseModel):
    id: AliquotId
    batch: BatchId
    responsible_person: UserId
    creation_time: CreationTime | None = None
    experiments: list[ExperimentId] = []

class Experiment(BaseModel):
    id: ExperimentId
    batch: BatchId
    title: str
    description: str
    responsible_person: UserId
    date: CreationTime | None = None
    aliquots: list[AliquotId] = []
