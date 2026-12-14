from database.constants import not_implemented
from model.sequencing   import Sample, SequencingExperiment


class SequencingDB:
    """Interface for storing and retrieving sequencing experiments."""

    def create_experiment(self, experiment: SequencingExperiment) -> SequencingExperiment:
        not_implemented()

    def add_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def get_sequencing_experiment(self, experiment_id: str) -> SequencingExperiment | None:
        not_implemented()

