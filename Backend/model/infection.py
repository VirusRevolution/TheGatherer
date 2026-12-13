import re
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, model_validator
from model.base import BatchId, CreationTime, ExperimentId, FileId

class InfectionBatchDetails(BaseModel):
    batch_id: BatchId
    batch_number: str
    batch_prep_date: datetime | None = None
    cell_culture_passage: str | None = None
    material_type: str | None = None
    material_volume: str | None = None
    physical_state: str | None = None
    reconstitution_method: str | None = None
    culture_medium: str | None = None
    antibiotics: str | None = None
    titer: str | None = None
    storage_spec: str | None = None
    contamination: str | None = None
    treatment: str | None = None
    identity_methods: str | None = None
    notes: str | None = None
    
class Virus(BaseModel):
    name:    str
    strain:  str | None = None
    species: str | None = None
    genus:   str | None = None
    family:  str | None = None
    order:   str | None = None

class Propagation(BaseModel):
    type:       str | None = None
    substrate:  str | None = None
    incubation: str | None = None
    expected_effect: str | None = None

class Sample(BaseModel):
    id: int
    experiment_id: ExperimentId
    sample_code: str
    virus: Virus
    propagation: Propagation
    host_name: str | None = None
    providing_institution: str | None = None
    providing_date: datetime | None = None
    reference_doi: str | None = None
    notes: str | None = None
    files: list[FileId] = []