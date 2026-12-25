from datetime import datetime
from enum import StrEnum
from typing import Literal, TypeAlias, NewType

from pydantic import BaseModel, Field

"""
NewType is used only on types, that SHALL NOT BE RESOLVED TO ITS BASE TYPE by get_model_description(…) in api.py!
"""

AliquotId     = str
BatchId       = NewType("BatchId", str)
CreationTime  = datetime
Email         = str # used as user id
ExperimentId  = str
Hash          = str
FileId        = Hash
SampleId      = str
UserId        = NewType("UserId", Email) # this usually is an email address


class ProjectGroup(StrEnum):
    A01 = "A01"
    A02 = "A02"
    A03 = "A03"
    A04 = "A04"
    B01 = "B01"
    B02 = "B02"
    B03 = "B03"
    B04 = "B04"
    C01 = "C01"
    C02 = "C02"
    C03 = "C03"
    C04 = "C04"
    Z01 = "Z01"
    Z02 = "Z02"
    Z03 = "Z03"
    Z04 = "Z04"
    Z05 = "Z05"



# https://vj.srsoftware.de/wiki/CRC%20Data%20formats%3A%20Top%20levels/view

class Batch(BaseModel):
    id: BatchId
    virus: str
    responsible_person: UserId
    creation_time: CreationTime | None = None

class Aliquot(BaseModel):
    id: AliquotId
    batch: BatchId = Field(frozen=True) # non-editable in forms
    responsible_person: UserId
    creation_time: CreationTime | None = None
    experiments: list[ExperimentId] = Field(default=[], repr=False) # hidden in forms

class Experiment(BaseModel):
    batch: BatchId = Field(frozen=True)
    aliquots: list[AliquotId] = Field(default=[], frozen=True)
    id: ExperimentId # non-editable in forms
    title: str
    description: str
    responsible_person: UserId
    date: CreationTime | None = None


class File(BaseModel):
    id: FileId
    name: str
    description: str
    date: CreationTime | None
    uploader: UserId
    size: int | None = None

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
