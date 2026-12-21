from constants.misc         import GET, POST
from database.file_api      import FileDB
from database.raman_api     import RamanDB
from database.top_level_api import TopLevelDB
from datetime               import datetime
from fastapi                import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from filestore.filestore    import FileStore
from model.base             import Experiment, ExperimentId, SampleId
from model.errors           import FileAlreadyUploaded
from model.raman            import RamanExperiment, Sample
from model.user             import SessionData, User
from pathlib                import Path
from pymysql.err            import IntegrityError
from session.manager        import SessionManager
from typing                 import Annotated, NoReturn
from uuid                   import uuid4


class RamanAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, raman_db: RamanDB, top_level_db: TopLevelDB, file_db: FileDB, file_store: FileStore):
        super().__init__()
        self._raman_db     = raman_db
        self._top_level_db = top_level_db

        def get_experiment(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> RamanExperiment:
            return self._get_experiment_or_404(experiment_id)

        def get_samples(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> list[Sample]:
            self.check_experiment_access(session.user, experiment_id)
            return self._raman_db.get_raman_samples(experiment_id)

        def create_experiment(raman: RamanExperiment, session: Annotated[SessionData, Depends(session_manager)]) -> RamanExperiment:
            self.check_experiment_access(session.user, raman.experiment)
            try:
                return self._raman_db.create_raman_experiment(raman)
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def add_sample(sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            self.check_experiment_access(session.user, sample.experiment)
            if not sample.id.strip():
                raise HTTPException(422, "Enter a sample name")
            try:
                return self._raman_db.add_raman_sample(sample)
            except LookupError as error:
                raise HTTPException(404, "Raman record does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        async def add_sample_file(file: Annotated[UploadFile, File()], description: Annotated[str, Form()], experiment_id: ExperimentId, sample_id: SampleId, session: Annotated[SessionData, Depends(session_manager)], upload_date: Annotated[datetime | None, Form()] = None) -> Sample:
            experiment = self.check_experiment_access(session.user, experiment_id)
            samples = self._raman_db.get_raman_samples(experiment_id, sample_id)
            if not samples:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No sample with id = {sample_id} in experiment {experiment_id}")

            filename = file.filename or str(uuid4())
            storage = await file_store.store(file, batch_id=experiment.batch, relative_file_path=Path("experiment", experiment_id, "raman", "sample", str(sample_id), filename))
            try:
                stored_file = file_db.store(storage, file.filename or storage.id, description, session.user.id, upload_date)
            except FileAlreadyUploaded as error:
                await file_store.remove(storage.location)
                stored_file = error.existing_copy
            return self._raman_db.add_raman_sample_file(samples[0], stored_file)

        self.add_api_route("", create_experiment, methods=[POST], status_code=status.HTTP_201_CREATED, response_model=RamanExperiment)
        self.add_api_route("/samples", add_sample, methods=[POST], status_code=201)
        self.add_api_route("/samples/{experiment_id}", get_samples, methods=[GET])
        self.add_api_route("/samples/{experiment_id}/files", add_sample_file, methods=[POST])
        self.add_api_route("/{experiment_id}", get_experiment, methods=[GET], response_model=RamanExperiment)

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> RamanExperiment:
        experiment = self._top_level_db.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment {experiment_id!r} does not exist")
        raman = self._raman_db.get_raman_experiment(experiment_id)
        if raman is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Raman record for experiment {experiment_id!r} does not exist")
        return raman

    def check_experiment_access(self, user: User, experiment: ExperimentId) -> Experiment:
        experiment = self._top_level_db.get_experiment(experiment)
        if not experiment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"The experiment you are trying to access ({experiment}) does not exist!")
        if user.is_admin or experiment.responsible_person == user.id:
            return experiment
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the responsible person or an admin may access this experiment")

    @staticmethod
    def _raise_integrity_error(error: IntegrityError) -> NoReturn:
        error_code = error.args[0] if error.args else None
        if error_code == 1062:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An experiment or sample with this identifier already exists") from error
        if error_code == 1452:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The referenced experiment does not exist") from error
        raise error