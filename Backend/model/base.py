from datetime import datetime
from typing import Literal, TypeAlias

from pydantic import BaseModel

AliquotId    = str
BatchId      = str
CreationTime = datetime
Email        = str # used as user id
ExperimentId = str
Hash         = str
FileId       = Hash
SampleId     = str
UserId       = Email # this usually is an email address
NanoparticleProjectGroupNumber: TypeAlias = Literal["C03", "A04", "Z03", "C02"]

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
    id: FileId
    name: str
    description: str
    date: CreationTime | None
    uploader: UserId
    file_size: int | None = None
    notes: str | None = None

class StorageLocation(BaseModel):
    pass

class S3(StorageLocation):
    bucket: str
    path: str

    def __str__(self) -> str:
        return f"s3[{self.bucket}]:{self.path}"

class FileSystem(StorageLocation):
    path: str

    def __str__(self):
        return f"file:{self.path}"

class Storage(BaseModel):
    id:       FileId
    location: StorageLocation