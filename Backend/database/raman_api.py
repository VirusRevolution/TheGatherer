from database.constants import not_implemented
from model.base          import ExperimentId, SampleId, File
from model.raman         import RamanExperiment, Sample


class RamanDB:
    """Interface for storing and retrieving Raman experiments."""

    def add_raman_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def add_raman_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()
        
    def create_raman_experiment(self, experiment: RamanExperiment) -> RamanExperiment:
        not_implemented()

    def get_raman_samples(self, experiment: ExperimentId, sample_id: SampleId | None = None) -> list[Sample]:
        not_implemented()

    def get_raman_experiment(self, experiment: ExperimentId) -> RamanExperiment | None:
        not_implemented()