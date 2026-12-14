from datetime   import datetime
from pydantic   import BaseModel

AliquotId    = str
BatchId      = str
CreationTime = datetime
Email        = str # used as user id
ExperimentId = str
Hash         = str
FileId       = Hash
SampleId     = str
UserId       = Email # this usually is an email address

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


class File(BaseModel):
    id: Hash
    name: str
    description: str
    date: CreationTime | None
    uploader: UserId