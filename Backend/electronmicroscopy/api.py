from datetime import datetime
from pathlib import Path
from typing import Annotated, NoReturn
from uuid import uuid4

from constants.misc import DELETE, GET, POST
from database.electronmicroscopy_api import ElectronMicroscopyDB
from database.file_api import FileDB
from database.top_level_api import TopLevelDB
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from filestore.filestore import FileStore
from model.base import Experiment, ExperimentId, SampleId
from model.electronmicroscopy import ImagingModalities, Sample, SamplePreparation
from model.errors import FileAlreadyUploaded
from model.user import SessionData
from pymysql.err import IntegrityError
from session.manager import SessionManager


class ElectronMicroscopyAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, em_db: ElectronMicroscopyDB, top_level_db: TopLevelDB, file_db: FileDB, file_store: FileStore):
        super().__init__()
        self._top_level_db = top_level_db

        def list_sample_preparations(session: Annotated[SessionData, Depends(session_manager)]) -> list[SamplePreparation]:
            responsible_person = None if session.user.is_admin else session.user.id
            return em_db.list_em_sample_preparations(responsible_person)

        def create_sample_preparation(preparation: SamplePreparation, session: Annotated[SessionData, Depends(session_manager)]) -> SamplePreparation:
            experiment = self._get_experiment_or_404(preparation.experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            try:
                return em_db.create_em_sample_preparation(preparation)
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def get_sample_preparation(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> SamplePreparation:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            preparation = em_db.get_em_sample_preparation(experiment_id)
            if preparation is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy sample preparation for experiment {experiment_id!r} does not exist")
            return preparation

        def update_sample_preparation(experiment_id: ExperimentId, preparation: SamplePreparation, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            if preparation.experiment_id != experiment_id:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "The path experiment_id must match the sample preparation experiment_id")
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if em_db.get_em_sample_preparation(experiment_id) is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy sample preparation for experiment {experiment_id!r} does not exist")
            try:
                em_db.update_em_sample_preparation(preparation, None if session.user.is_admin else session.user.id)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy sample preparation for experiment {experiment_id!r} does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def list_imaging_modalities(session: Annotated[SessionData, Depends(session_manager)]) -> list[ImagingModalities]:
            responsible_person = None if session.user.is_admin else session.user.id
            return em_db.list_em_imaging_modalities(responsible_person)

        def create_imaging_modalities(imaging: ImagingModalities, session: Annotated[SessionData, Depends(session_manager)]) -> ImagingModalities:
            experiment = self._get_experiment_or_404(imaging.experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            try:
                return em_db.create_em_imaging_modalities(imaging)
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def get_imaging_modalities(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> ImagingModalities:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            imaging = em_db.get_em_imaging_modalities(experiment_id)
            if imaging is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy imaging modalities for experiment {experiment_id!r} does not exist")
            return imaging

        def update_imaging_modalities(experiment_id: ExperimentId, imaging: ImagingModalities, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            if imaging.experiment_id != experiment_id:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "The path experiment_id must match the imaging modalities experiment_id")
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if em_db.get_em_imaging_modalities(experiment_id) is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy imaging modalities for experiment {experiment_id!r} does not exist")
            try:
                em_db.update_em_imaging_modalities(imaging, None if session.user.is_admin else session.user.id)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy imaging modalities for experiment {experiment_id!r} does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def delete_experiment(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            try:
                em_db.delete_em_experiment(experiment_id, None if session.user.is_admin else session.user.id)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Electron microscopy experiment {experiment_id!r} does not exist") from error

        def get_samples(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> list[Sample]:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            return em_db.get_em_samples(experiment_id)

        def add_sample(experiment_id: ExperimentId, sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if sample.experiment_id != experiment_id:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "The path experiment_id must match the sample experiment_id")
            if not sample.id.strip():
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Enter a sample ID")
            try:
                return em_db.add_em_sample(experiment_id, sample)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Experiment {experiment_id!r} does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        async def add_sample_file(
            file: Annotated[UploadFile, File()],
            description: Annotated[str, Form()],
            experiment_id: ExperimentId,
            sample_id: SampleId,
            session: Annotated[SessionData, Depends(session_manager)],
            upload_date: Annotated[datetime | None, Form()] = None,
        ) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            sample = em_db.get_em_sample(sample_id, experiment_id)
            if sample is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No electron microscopy sample with id = {sample_id} in experiment {experiment_id}")

            filename = file.filename or str(uuid4())
            storage = await file_store.store(file, batch_id=experiment.batch, relative_file_path=Path("experiment", experiment_id, "electronmicroscopy", str(sample_id), filename))
            try:
                stored_file = file_db.store(storage, filename, description, session.user.id, upload_date, size=file.size)
            except FileAlreadyUploaded as error:
                await file_store.remove(storage.location)
                stored_file = error.existing_copy
            return em_db.add_em_sample_file(sample, stored_file)

        self.add_api_route("/preparation", list_sample_preparations, methods=[GET])
        self.add_api_route("/preparation", create_sample_preparation, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/imaging", list_imaging_modalities, methods=[GET])
        self.add_api_route("/imaging", create_imaging_modalities, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/{experiment_id}/preparation", get_sample_preparation, methods=[GET])
        self.add_api_route("/{experiment_id}/preparation", update_sample_preparation, methods=[POST], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}/imaging", get_imaging_modalities, methods=[GET])
        self.add_api_route("/{experiment_id}/imaging", update_imaging_modalities, methods=[POST], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}", delete_experiment, methods=[DELETE], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}/samples", get_samples, methods=[GET])
        self.add_api_route("/{experiment_id}/samples", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/{experiment_id}/samples/{sample_id}/files", add_sample_file, methods=[POST])

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> Experiment:
        experiment = self._top_level_db.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"Failed to find experiment {experiment_id}")
        return experiment

    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the responsible person or an admin may access this experiment")

    @staticmethod
    def _raise_integrity_error(error: IntegrityError) -> NoReturn:
        error_code = error.args[0] if error.args else None
        if error_code == 1062:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An electron microscopy record or sample with this identifier already exists") from error
        if error_code == 1452:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A referenced experiment, batch, sample, file, or user does not exist") from error
        raise error
