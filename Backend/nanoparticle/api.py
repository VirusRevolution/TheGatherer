from constants.misc import GET, POST, PUT, DELETE
from database.file_api import FileDB
from database.nanoparticle_api import NanoparticleDB
from database.top_level_api import TopLevelDB
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from filestore.filestore import FileStore
from model.base import BatchId, Experiment, ExperimentId, UserId
from model.errors import FileAlreadyUploaded
from model.nanoparticle import NanoparticleBatchDetails, NanoparticleExperimentSetup, NanoparticleSample
from model.user import SessionData
from pathlib import Path
from pymysql.err import IntegrityError
from session.manager import SessionManager
from typing import Annotated, NoReturn
from uuid import uuid4


class NanoparticleAPI(APIRouter):
    def __init__(
        self,
        session_manager: SessionManager,
        nanoparticle_db: NanoparticleDB,
        top_level_db: TopLevelDB,
        file_db: FileDB,
        store: FileStore,
    ):
        super().__init__()
        self._nanoparticle_db = nanoparticle_db
        self._top_level_db = top_level_db
        self._file_db = file_db
        self._store = store

        def list_experiments(
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> list[NanoparticleExperimentSetup]:
            responsible_person = None if session.user.is_admin else session.user.id
            return self._nanoparticle_db.list_nanoparticle_experiments(responsible_person)

        def get_experiment(
            experiment_id: ExperimentId,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> NanoparticleExperimentSetup:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            nanoparticle = self._nanoparticle_db.get_nanoparticle_experiment(experiment_id)
            if nanoparticle is None:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    f"Nanoparticle data for experiment {experiment_id!r} does not exist",
                )
            return nanoparticle

        def get_samples(
            experiment_id: ExperimentId,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> list[NanoparticleSample]:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            return self._nanoparticle_db.get_nanoparticle_samples(experiment_id)

        def create_experiment(
            nanoparticle: NanoparticleExperimentSetup,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> NanoparticleExperimentSetup:
            experiment = self._get_experiment_or_404(nanoparticle.experiment)
            self._require_owner_or_admin(experiment.responsible_person, session)
            try:
                return self._nanoparticle_db.create_nanoparticle_experiment(nanoparticle)
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def add_sample(
            experiment_id: ExperimentId,
            sample: NanoparticleSample,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> NanoparticleSample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if sample.experiment_id != experiment_id:
                raise HTTPException(
                    status.HTTP_422_UNPROCESSABLE_ENTITY,
                    "The path experiment_id must match the sample experiment_id",
                )
            try:
                return self._nanoparticle_db.add_nanoparticle_sample(experiment_id, sample)
            except LookupError as error:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    "Nanoparticle experiment setup does not exist",
                ) from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def update_experiment(
            experiment_id: ExperimentId,
            nanoparticle: NanoparticleExperimentSetup,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> None:
            if nanoparticle.experiment != experiment_id:
                raise HTTPException(
                    status.HTTP_422_UNPROCESSABLE_ENTITY,
                    "The path experiment_id must match the nanoparticle experiment",
                )
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            existing = self._nanoparticle_db.get_nanoparticle_experiment(experiment_id)
            if existing is None:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    f"Nanoparticle data for experiment {experiment_id!r} does not exist",
                )
            try:
                self._nanoparticle_db.update_nanoparticle_experiment(
                    nanoparticle,
                    None if session.user.is_admin else session.user.id,
                )
            except LookupError as error:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    f"Nanoparticle experiment {experiment_id!r} does not exist",
                ) from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def delete_experiment(
            experiment_id: ExperimentId,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> None:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            try:
                self._nanoparticle_db.delete_nanoparticle_experiment(
                    experiment_id,
                    None if session.user.is_admin else session.user.id,
                )
            except LookupError as error:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    f"Nanoparticle experiment {experiment_id!r} does not exist",
                ) from error

        def get_batch_details(
            batch_id: BatchId,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> NanoparticleBatchDetails:
            batch = self._top_level_db.get_batch(batch_id)
            if batch is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No batch data for id = {batch_id}")
            self._require_owner_or_admin(batch.responsible_person, session)
            details = self._nanoparticle_db.get_nanoparticle_batch_details(batch_id)
            if details is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No nanoparticle batch data for id = {batch_id}")
            return details

        def save_batch_details(
            batch_id: BatchId,
            details: NanoparticleBatchDetails,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> NanoparticleBatchDetails:
            if details.batch_id != batch_id:
                raise HTTPException(
                    status.HTTP_422_UNPROCESSABLE_ENTITY,
                    "The path batch_id must match the nanoparticle batch_id",
                )
            batch = self._top_level_db.get_batch(batch_id)
            if batch is None:
                raise HTTPException(status.HTTP_412_PRECONDITION_FAILED, f"Unknown batch: {batch_id}!")
            self._require_owner_or_admin(batch.responsible_person, session)
            if self._nanoparticle_db.get_nanoparticle_batch_details(batch_id) is not None:
                raise HTTPException(
                    status.HTTP_409_CONFLICT,
                    f"Nanoparticle batch details for Batch {batch_id} already exist!",
                )
            try:
                return self._nanoparticle_db.create_nanoparticle_batch(details)
            except IntegrityError as error:
                self._raise_integrity_error(error)

        async def add_sample_file(
            file: Annotated[UploadFile, File()],
            description: Annotated[str, Form()],
            experiment_id: ExperimentId,
            sample_id: str,
            session: Annotated[SessionData, Depends(session_manager)],
            notes: Annotated[str | None, Form()] = None,
        ) -> NanoparticleSample:
            try:
                parsed_sample_id = int(sample_id)
            except ValueError:
                raise HTTPException(
                    status.HTTP_422_UNPROCESSABLE_CONTENT,
                    f"Expected sample id to be integer, received {sample_id}",
                )
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            sample = self._nanoparticle_db.get_nanoparticle_sample(parsed_sample_id, experiment_id)
            if sample is None:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    f"No nanoparticle sample with id = {parsed_sample_id} in experiment {experiment_id}",
                )

            filename = file.filename or str(uuid4())
            storage = await self._store.store(
                file,
                batch_id=experiment.batch,
                relative_file_path=Path("experiment", experiment_id, "nanoparticle", str(parsed_sample_id), filename),
            )
            try:
                stored_file = self._file_db.store(
                    storage,
                    filename,
                    description,
                    session.user.id,
                    None,
                    file_size=file.size,
                    notes=notes,
                )
            except FileAlreadyUploaded as error:
                await self._store.remove(storage.location)
                stored_file = error.existing_copy
            return self._nanoparticle_db.add_nanoparticle_sample_file(sample, stored_file)

        self.add_api_route("", list_experiments, methods=[GET])
        self.add_api_route("", create_experiment, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/batch/{batch_id}", get_batch_details, methods=[GET])
        self.add_api_route("/batch/{batch_id}", save_batch_details, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/experiment/{experiment_id}", get_samples, methods=[GET])
        self.add_api_route("/experiment/{experiment_id}", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/experiment/{experiment_id}/sample/{sample_id}", add_sample_file, methods=[POST])
        self.add_api_route("/{experiment_id}", get_experiment, methods=[GET])
        self.add_api_route("/{experiment_id}", update_experiment, methods=[PUT], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}", delete_experiment, methods=[DELETE], status_code=status.HTTP_204_NO_CONTENT)

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> Experiment:
        experiment = self._top_level_db.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"Failed to find experiment {experiment_id}")
        return experiment

    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the responsible person or an admin may access this experiment",
            )

    @staticmethod
    def _raise_integrity_error(error: IntegrityError) -> NoReturn:
        error_code = error.args[0] if error.args else None
        if error_code == 1062:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An experiment or nanoparticle record already exists",
            )
        if error_code == 1452:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A referenced experiment, batch, sample, file, or user does not exist",
            )
        raise error
