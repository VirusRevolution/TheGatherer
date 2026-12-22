from database.constants         import not_implemented
from model.base                 import ExperimentId, SampleId, File
from model.raman_spectroscopy   import RamanSpectroscopyExperiment, Sample


class RamanSpectroscopyDB:
    """Interface for storing and retrieving Raman Spectroscopy experiments."""

    def add_raman_spectroscopy_sample(self, sample: Sample) -> Sample:
        not_implemented()

    def add_raman_spectroscopy_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()
        
    def create_raman_spectroscopy_experiment(self, experiment: RamanSpectroscopyExperiment) -> RamanSpectroscopyExperiment:
        not_implemented()

    def get_raman_spectroscopy_samples(self, experiment: ExperimentId, sample_id: SampleId | None = None) -> list[Sample]:
        not_implemented()

    def get_raman_spectroscopy_experiment(self, experiment: ExperimentId) -> RamanSpectroscopyExperiment | None:
        not_implemented()