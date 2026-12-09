import re

from pydantic import BaseModel, Field, field_validator, model_validator

from model.base import CreationTime, UserId
from model.top_levels import Aliquot


class GeneralInformation(BaseModel):
    id: str
    title: str
    description: str
    responsible_person: UserId
    date: CreationTime


class SamplePreparation(BaseModel):
    extraction_method: str
    library_preparation: str


class SampleInformation(BaseModel):
    number: int | None = None
    sample_id: str | None = None
    run_id: int | None = None
    host_species: str | None = None
    virus_species: str | None = None
    virus_strain: str | None = None
    treatment_genotype: str | None = None
    host_tissue_cell_type: str | None = None
    moi: float | None = None
    age_timepoint_value: float | None = None
    age_timepoint_unit: str | None = None
    material_type: str | None = None
    concentration_ng_per_ul: float | None = None
    total_volume_ul: float | None = None
    ratio_260_280: float | None = None
    ratio_260_230: float | None = None
    aliquot: Aliquot | None = None
    notes: str | None = None

    @field_validator("age_timepoint_value")
    @classmethod
    def validate_nonnegative_timepoint(cls, value):
        if value is not None and value < 0:
            raise ValueError("Age/timepoint must be zero or greater")
        return value

    @model_validator(mode="after")
    def require_at_least_one_value(self):
        has_timepoint_value = self.age_timepoint_value is not None
        has_timepoint_unit = bool(
            self.age_timepoint_unit and self.age_timepoint_unit.strip()
        )
        if has_timepoint_value != has_timepoint_unit:
            raise ValueError("Age/timepoint requires both a value and a unit")

        if not any(
            value is not None and (not isinstance(value, str) or value.strip())
            for value in self.model_dump().values()
        ):
            raise ValueError("A sample needs at least one populated field")
        return self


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


class SequencingStrategy(BaseModel):
    sequencer: str
    notes: str | None = None
    r1: float
    r2: float
    i1: float
    i2: float


class SequencingExperiment(BaseModel):
    general: GeneralInformation
    preparation: SamplePreparation
    samples: list[SampleInformation] = Field(default_factory=list)
    sample_files: list[SampleFile] = Field(default_factory=list)
    strategy: SequencingStrategy
