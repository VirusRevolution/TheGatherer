from database.constants import not_implemented
from model.base import ExperimentId
from model.sequencing   import Sample, SequencingExperiment


class SequencingDB:
    """Interface for storing and retrieving sequencing experiments."""

    def add_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def create_experiment(self, experiment: SequencingExperiment) -> SequencingExperiment:
        not_implemented()

    def get_samples(self, experiment: ExperimentId) -> list[Sample]:
        not_implemented()

    def get_sequencing_experiment(self, experiment: ExperimentId) -> SequencingExperiment | None:
        not_implemented()

