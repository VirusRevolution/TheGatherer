from database.constants import not_implemented
from model.base import BatchId, ExperimentId, File, UserId
from model.nanoparticle import (
    NanoparticleBatchDetails,
    NanoparticleExperimentSetup,
    NanoparticleSample,
)


class NanoparticleDB:
    """Database interface for nanoparticle experiments."""

    def _create_nanoparticle_tables(self):
        not_implemented()

    def add_nanoparticle_sample(self, experiment_id: ExperimentId, sample: NanoparticleSample) -> NanoparticleSample:
        not_implemented()

    def add_nanoparticle_sample_file(self, sample: NanoparticleSample, file: File) -> NanoparticleSample:
        not_implemented()

    def create_nanoparticle_batch(self, batch: NanoparticleBatchDetails) -> NanoparticleBatchDetails:
        not_implemented()

    def create_nanoparticle_experiment(self, experiment: NanoparticleExperimentSetup) -> NanoparticleExperimentSetup:
        not_implemented()

    def delete_nanoparticle_experiment(self, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        not_implemented()

    def get_nanoparticle_batch_details(self, batch_id: BatchId) -> NanoparticleBatchDetails | None:
        not_implemented()

    def get_nanoparticle_experiment(self, experiment_id: ExperimentId) -> NanoparticleExperimentSetup | get:
        not_implemented()

    def get_nanoparticle_sample(self, sample_id: int, experiment_id: ExperimentId) -> NanoparticleSample | None:
        not_implemented()

    def get_nanoparticle_samples(self, experiment_id: ExperimentId) -> list[NanoparticleSample]:
        not_implemented()

    def list_nanoparticle_experiments(self, responsible_person: UserId | None = None) -> list[NanoparticleExperimentSetup]:
        not_implemented()

    def update_nanoparticle_experiment(self, experiment: NanoparticleExperimentSetup, responsible_person: UserId | None = None) -> NanoparticleExperimentSetup:
        not_implemented()
