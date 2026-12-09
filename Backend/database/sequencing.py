from database.constants import not_implemented
from model.sequencing import SequencingExperiment


class SequencingDB:
    """Interface for storing and retrieving sequencing experiments."""

    def create_sequencing_experiment(self, experiment: SequencingExperiment) -> None:
        not_implemented()

    def get_sequencing_experiment(
        self, experiment_id: str
    ) -> SequencingExperiment | None:
        not_implemented()

    def list_sequencing_experiments(self) -> list[SequencingExperiment]:
        not_implemented()

    def update_sequencing_experiment(self, experiment: SequencingExperiment) -> None:
        not_implemented()

    def delete_sequencing_experiment(self, experiment_id: str) -> None:
        not_implemented()
