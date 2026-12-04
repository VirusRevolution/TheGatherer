import re
from datetime import datetime

from pydantic import BaseModel, Field, root_validator, validator

from model.top_levels import Aliquot
from model.user import User


class GeneralInformation(BaseModel):
    id: str
    title: str
    description: str
    responsible_person: User
    date: datetime
    batch_id: str

    #require_responsible_person is a model-level check. It accepts a non-blank name or email, and rejects the model if both are missing or whitespace.
    @root_validator(skip_on_failure=True)
    def require_responsible_person(cls, values):
        if not any(
            isinstance(value, str) and value.strip()
            for value in (
                values.get("responsible_person_name"),
                values.get("responsible_person_email"),
            )
        ):
            raise ValueError("A responsible person needs a name or email")
        return values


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
    material_type_concentration_ng_per_ul: float | None = None
    total_volume_ul: float | None = None
    ratio_260_280: float | None = None
    ratio_260_230: float | None = None
    aliquot: Aliquot | None = None
    notes: str | None = None

    #require_at_least_one_value first requires age/timepoint value and unit to be supplied together. Then it rejects a sample if every field is None or blank. Numeric zero counts as a supplied value.
    @root_validator(skip_on_failure=True)
    def require_at_least_one_value(cls, values):
        has_timepoint_value = values.get("age_timepoint_value") is not None
        timepoint_unit = values.get("age_timepoint_unit")
        has_timepoint_unit = isinstance(timepoint_unit, str) and bool(timepoint_unit.strip())
        if has_timepoint_value != has_timepoint_unit:
            raise ValueError("Age/timepoint requires both a value and a unit")

        if not any(
            value is not None and (not isinstance(value, str) or value.strip())
            for value in values.values()
        ):
            raise ValueError("A sample needs at least one populated field")
        return values


class SampleFile(BaseModel):
    file_hash: str
    file_name: str
    info: str | None = None
    file_date: datetime

    #validate_md5 checks that the entire file_hash is exactly 32 hexadecimal characters.
    # TODO: Pydantic V1 style `@validator` validators are deprecated. You should migrate to Pydantic V2 style `@field_validator` validators, see the migration guide for more details
    @validator("file_hash")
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
