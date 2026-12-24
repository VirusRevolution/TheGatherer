from database.constants import not_implemented
from model.base         import BatchId, ExperimentId, File, UserId
from model.infection    import BatchDetails, Sample

class InfectionExperimentDB:
    """
    This class is an INTERFACE that abstracts methods required for infection experiment management.

    Methods we want to use in our application logic are defined here.
    The actual implementations are in the DB-specific implementations, e.g. mariadb.py
    """

    def _create_infection_tables(self):
        not_implemented()

    def list_infection_batches(self, batch_id: str) -> list[BatchDetails]:
        not_implemented()

    def create_infection_batch(self, batch: BatchDetails) -> BatchDetails:
        not_implemented()

    def create_infection_experiment(self, experiment: InfectionExperimentWrite) -> None:
        not_implemented()

    def add_infection_sample(self, experiment_id: str, sample: Sample, owner: UserId | None) -> bool:
        not_implemented()

    def get_infection_experiment(self, experiment_id: str) -> InfectionExperiment | None:
        not_implemented()

    def list_infection_experiments(self, responsible_person: UserId | None = None) -> list[InfectionExperiment]:
        not_implemented()

    def update_infection_experiment(self, experiment: InfectionExperimentWrite, responsible_person: UserId | None = None,) -> None:
        not_implemented()

    def delete_infection_experiment(self, experiment_id: str, responsible_person: UserId | None = None) -> None:
        not_implemented()

    def update_infection_batch(self, batch: BatchDetails) -> BatchDetails:
        not_implemented()

    def update_infection_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def get_batch_details(self, batch_id: BatchId) -> BatchDetails | None:
        not_implemented()

    def list_infection_samples(self, experiment_id: ExperimentId):
        not_implemented()

    def get_infection_sample(self, sample_id: int, experiment_id: ExperimentId) -> Sample | None:
        not_implemented()

    def add_infection_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()