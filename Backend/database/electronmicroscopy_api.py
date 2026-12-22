from database.constants import not_implemented
from model.base import ExperimentId, File, SampleId, UserId
from model.electronmicroscopy import (
    ImagingModalities,
    Sample,
    SamplePreparation,
)


class ElectronMicroscopyDB:
    """Database interface for electron microscopy experiments."""

    def _create_electron_microscopy_tables(self):
        not_implemented()

    def add_em_sample(self, experiment_id: ExperimentId, sample: Sample) -> Sample:
        not_implemented()

    def add_em_sample_file(self, sample: Sample, file: File) -> Sample:
        not_implemented()

    def create_em_imaging_modalities(self, imaging: ImagingModalities) -> ImagingModalities:
        not_implemented()

    def create_em_sample_preparation(self, preparation: SamplePreparation) -> SamplePreparation:
        not_implemented()

    def delete_em_experiment(self, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        not_implemented()

    def get_em_imaging_modalities(self, experiment_id: ExperimentId) -> ImagingModalities | None:
        not_implemented()

    def get_em_sample(self, sample_id: SampleId, experiment_id: ExperimentId) -> Sample | None:
        not_implemented()

    def get_em_sample_preparation(self, experiment_id: ExperimentId) -> SamplePreparation | None:
        not_implemented()

    def get_em_samples(self, experiment_id: ExperimentId) -> list[Sample]:
        not_implemented()

    def list_em_imaging_modalities(self, responsible_person: UserId | None = None) -> list[ImagingModalities]:
        not_implemented()

    def list_em_sample_preparations(self, responsible_person: UserId | None = None) -> list[SamplePreparation]:
        not_implemented()

    def update_em_imaging_modalities(self, imaging: ImagingModalities, responsible_person: UserId | None = None) -> None:
        not_implemented()

    def update_em_sample_preparation(self, preparation: SamplePreparation, responsible_person: UserId | None = None) -> None:
        not_implemented()
