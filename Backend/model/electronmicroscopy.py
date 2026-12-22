from enum import StrEnum

from pydantic import BaseModel

from model.base import Email, ExperimentId, FileId, ProjectGroup, SampleId


class SamplePreparationDetail(StrEnum):
    BLOTTING = "blotting"
    CRYO_TEM = "cryo-TEM"
    CHEMICAL_FIXATION = "chemical fixation"
    HIGH_PRESSURE_FREEZING = "High-pressure-freezing"
    ULTRAMICROTOMY = "ultramicrotomy"
    CRITICAL_POINT_DRYING = "critical-point drying"


class Instrument(StrEnum):
    TEM_TECNAI = "TEM-Tecnai"
    TEM_TITAN_KRIOS = "TEM-Titan-Krios"
    SEM_ZEISS_SIGMA_VP = "SEM-Zeiss Sigma VP"
    SEM_APREO2 = "SEM: Apreo2"


class ImagingModality(StrEnum):
    CETA = "CETA"
    FALCON = "Falcon"
    ENERGY_FILTERED = "Energy-Filtered"
    TOMOGRAPHY = "Tomography"
    SINGLE_PARTICLE_ANALYSIS = "Single-Particle-Analysis"


class SamplePreparation(BaseModel):
    experiment_id: ExperimentId
    sample_preparation_details: list[SamplePreparationDetail] = []
    sample_prep_additional_details: str | None = None
    notes: str | None = None


class ImagingModalities(BaseModel):
    experiment_id: ExperimentId
    instrument: Instrument
    imaging_modality_notes: list[ImagingModality] = []
    sample_quality_remarks: str | None = None
    notes: str | None = None


class Sample(BaseModel):
    id: SampleId
    experiment_id: ExperimentId
    sample_provider_name: str | None = None
    sample_provider_email: Email | None = None
    sample_provider_project: ProjectGroup | None = None
    notes: str | None = None
    files: list[FileId] = []
