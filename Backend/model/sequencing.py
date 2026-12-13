from model.base import Experiment, ExperimentId, FileId, SampleId
from pydantic   import BaseModel, field_validator, model_validator


class SamplePreparation(BaseModel):
    extraction_method: str
    library_preparation: str


class Sample(BaseModel):
    id: SampleId
    experiment: ExperimentId
    number: int | None = None
    run_id: int | None = None
    host_species: str | None = None
    virus_species: str | None = None
    virus_strain: str | None = None
    treatment_genotype: str | None = None
    host_tissue_cell_type: str | None = None
    moi: float | None = None
    age: float | None = None # seconds
    material_type: str | None = None
    concentration_ng_per_ul: float | None = None
    total_volume_ul: float | None = None
    ratio_260_280: float | None = None
    ratio_260_230: float | None = None
    notes: str | None = None
    files: list[FileId]

    @field_validator("age")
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

class SequencingStrategy(BaseModel):
    sequencer: str
    notes: str | None = None
    r1: float
    r2: float
    i1: float
    i2: float


class SequencingExperiment(BaseModel):
    experiment: ExperimentId
    preparation: SamplePreparation
    strategy: SequencingStrategy
    samples: list[Sample] = []