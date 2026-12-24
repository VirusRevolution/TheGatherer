from database.constants import not_implemented
from model.base import ExperimentId, File, SampleId
from model.sequencing   import Sample, SequencingExperiment


class SequencingDB:
    """Interface for storing and retrieving sequencing experiments."""

    def add_sequencing_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def add_sequencing_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()

    def create_sequencing_experiment(self, experiment: SequencingExperiment) -> SequencingExperiment:
        not_implemented()

    def update_sequencing_experiment(self, experiment: SequencingExperiment) -> None:
        not_implemented()

    def update_sequencing_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def get_sequencing_samples(self, experiment: ExperimentId, sample_id: SampleId | None = None) -> list[Sample]:
        not_implemented()

    def get_sequencing_experiment(self, experiment: ExperimentId) -> SequencingExperiment | None:
        not_implemented()

