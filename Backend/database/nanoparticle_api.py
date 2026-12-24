from database.constants import not_implemented
from model.base import BatchId, ExperimentId, File, UserId
from model.nanoparticle import (
    BatchDetails,
    ExperimentSetup,
    Sample,
)


class NanoparticleDB:
    """Database interface for nanoparticle experiments."""

    def _create_nanoparticle_tables(self):
        not_implemented()

    def add_nanoparticle_sample(self, experiment_id: ExperimentId, sample: Sample) -> Sample:
        not_implemented()

    def update_nanoparticle_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def add_nanoparticle_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()

    def create_nanoparticle_batch(self, batch: BatchDetails) -> BatchDetails:
        not_implemented()

    def create_nanoparticle_experiment(self, experiment: ExperimentSetup) -> ExperimentSetup:
        not_implemented()

    def delete_nanoparticle_experiment(self, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        not_implemented()

    def get_nanoparticle_batch_details(self, batch_id: BatchId) -> BatchDetails | None:
        not_implemented()

    def get_nanoparticle_experiment(self, experiment_id: ExperimentId) -> ExperimentSetup | get:
        not_implemented()

    def get_nanoparticle_sample(self, sample_id: int, experiment_id: ExperimentId) -> Sample | None:
        not_implemented()

    def get_nanoparticle_samples(self, experiment_id: ExperimentId) -> list[Sample]:
        not_implemented()

    def list_nanoparticle_experiments(self, responsible_person: UserId | None = None) -> list[ExperimentSetup]:
        not_implemented()

    def update_nanoparticle_experiment(self, experiment: ExperimentSetup, responsible_person: UserId | None = None) -> ExperimentSetup:
        not_implemented()
