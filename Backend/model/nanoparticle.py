from pydantic import BaseModel

from model.base import BatchId, ExperimentId, FileId, NanoparticleProjectGroupNumber


class NanoparticleBatchDetails(BaseModel):
    batch_id: BatchId
    source_group: str | None = None


class NanoparticleExperimentSetup(BaseModel):
    experiment: ExperimentId
    measurement_technique: str | None = None
    description: str | None = None
    laser: str | None = None
    objective_lens: str | None = None
    delivery_fiber: str | None = None
    fiber_holder: str | None = None
    polarization_controller: str | None = None
    optical_filter: str | None = None
    camera: str | None = None
    temperature_sensor: str | None = None
    stage: str | None = None
    microscope: str | None = None
    fiber_type: str | None = None
    waveguide_fabrication: str | None = None
    waveguide_characteristics: str | None = None
    notes: str | None = None


class NanoparticleSample(BaseModel):
    id: int
    experiment_id: ExperimentId                 # I am not sure if should be experiment_id or experiment (NanoparticleExperimentSetup)
    sample_name: str
    sample_label: str | None = None
    project_group_number: NanoparticleProjectGroupNumber       # Is this correct? I think it should be a string, but I am not sure what the possible values are.
    contact_person: str
    sample_prep_method: str
    stock_concentration: str
    observation_volume: int
    detectable_particles_per_frame: int
    dilution_factor: str
    final_concentration: str
    total_prepared_volume: int
    storage_temp: int
    diameter: str | None = None
    pl_emission: str | None = None
    surface_ligands: str | None = None
    particle_size: str | None = None
    carboxyl_content: str | None = None
    type: str | None = None
    reference_doi: str | None = None
    exposure_time_ms: int
    fps: int
    temperature_deg_c: float
    notes: str | None = None
    files: list[FileId] = []                    # Not sureif this should be a separated table?! 
    
