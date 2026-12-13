import re
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, model_validator
from model.base import AliquotId, BatchId, CreationTime, UserId


class GeneralInformation(BaseModel):
    id: str
    title: str
    description: str
    responsible_person: UserId
    date: CreationTime
    aliquot: AliquotId | None = None


class InfectionBatchDetails(BaseModel):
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

class InfectionBatch(InfectionBatchDetails):
    batch_number: str
    batch_id: BatchId | None = None


class SampleInformation(BaseModel):
    sample_code: str
    batch_id: BatchId = Field(description="batch_number of the infection batch")
    aliquot: AliquotId | None = None
    virus_name: str
    virus_strain: str | None = None
    virus_species: str | None = None
    virus_genus: str | None = None
    virus_family: str | None = None
    virus_order: str | None = None
    host_name: str | None = None
    propagation_type: str | None = None
    propagation_substrate: str | None = None
    propagation_incubation: str | None = None
    propagation_expected_effect: str | None = None
    providing_institution: str | None = None
    providing_date: datetime | None = None
    reference_doi: str | None = None
    notes: str | None = None


class SampleFile(BaseModel):
    file_hash: str = Field(alias="hash")
    file_name: str
    info: str | None = None
    file_date: CreationTime
    @field_validator("file_hash")
    @classmethod
    def validate_md5(cls, value):
        if re.fullmatch(r"[0-9a-fA-F]{32}", value) is None:
            raise ValueError("file_hash must be a 32-character MD5 digest")
        return value


class InfectionExperimentWrite(BaseModel):
    general: GeneralInformation
    samples: list[SampleInformation] = Field(default_factory=list)
    sample_files: list[SampleFile] = Field(default_factory=list)

class InfectionExperiment(InfectionExperimentWrite):
    batches: list[InfectionBatch] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_unique_batch_numbers(self):
        numbers = [batch.batch_number for batch in self.batches]
        if len(numbers) != len(set(numbers)):
            raise ValueError("batch_number values must be unique within an experiment")
        return self