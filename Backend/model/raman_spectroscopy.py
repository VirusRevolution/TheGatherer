from model.base import ExperimentId, FileId, SampleId
from pydantic   import BaseModel


class SamplePreparation(BaseModel):
    antibiotic: str | None = None
    antibiotic_abbreviation: str | None = None
    incubation_duration_min: int | None = None
    concentration_mg_per_l: float | None = None
    growth_expected: bool | None = None
    experimentator: str | None = None
    raman_spectroscopy_operator: str | None = None
    notes: str | None = None


class Sample(BaseModel):
    id: SampleId
    experiment: ExperimentId
    notes: str | None = None
    files: list[FileId]


class ExperimentSetup(BaseModel):
    standard: bool | None = None
    standard_intensity: bool | None = None
    dark_background: bool | None = None
    reference_sample: bool | None = None
    interferent_sample: bool | None = None
    include: bool | None = None
    objective: str | None = None
    measurement_mode: str | None = None
    laser_wavelength_nm: int | None = None
    spectral_center_cm_inverse: float | None = None
    grating_lines_per_mm: int | None = None
    wavenumber_region_min_cm_inverse: int | None = None
    wavenumber_region_max_cm_inverse: int | None = None
    laser_power_mw: int | None = None
    integration_time_s: float | None = None
    subtract_me: bool | None = None
    theoretical_spectra_count: int | None = None
    medium: str | None = None
    notes: str | None = None


class RamanSpectroscopyExperiment(BaseModel):
    experiment: ExperimentId
    preparation: SamplePreparation
    setup: ExperimentSetup
    samples: list[SampleId] = []