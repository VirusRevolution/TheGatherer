from constants.misc          import DELETE, GET, POST, PUT
from database.file_api       import FileDB
from database.sequencing_api import SequencingDB
from database.top_level_api  import TopLevelDB
from datetime                import datetime
from fastapi                 import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from filestore.filestore     import FileStore
from model.base              import Experiment, ExperimentId, SampleId, UserId
from model.errors            import FileAlreadyUploaded
from model.sequencing        import Sample, SamplePreparation, SequencingExperiment, SequencingStrategy
from model.user              import SessionData, User
from pathlib                 import Path
from uuid                    import uuid4
from pymysql.err             import IntegrityError
from session.manager         import SessionManager
from typing                  import Annotated, NoReturn


class SequencingAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, sequencing_db: SequencingDB, top_level_db: TopLevelDB, file_db: FileDB, file_store: FileStore):
        super().__init__()
        self._sequencing_db = sequencing_db
        self._top_level_db  = top_level_db

        def list_experiments(session: Annotated[SessionData, Depends(session_manager)]) -> list[SequencingExperiment]:
            responsible_person = (None if session.user.is_admin else session.user.email)
            return self._sequencing_db.list_sequencing_experiments(responsible_person)

        def get_experiment(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> SequencingExperiment:
            return self._get_experiment_or_404(experiment_id)

        def get_samples(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> list[Sample]:
            self.check_experiment_access(session.user, experiment_id)
            return self._sequencing_db.get_sequencing_samples(experiment_id)

        def create_experiment(experiment: Experiment, samplePreparation: SamplePreparation, sequencingStrategy: SequencingStrategy, session: Annotated[SessionData, Depends(session_manager)]) -> Experiment:
            batch = top_level_db.get_batch(experiment.batch)
            if not batch:
                raise HTTPException(404,f"Referenced batch ({experiment.batch}) not found!")
            aliquots = [ aliquot for aliquot in top_level_db.list_aliquots(batch.id) if aliquot.id in experiment.aliquots ]
            if not len(aliquots):
                raise HTTPException(404,f"None of the referenced aliquots do belong to batch {batch.id}!")

            experiment = top_level_db.add_experiment(experiment)
            sequencing = SequencingExperiment(experiment = experiment.id, preparation=samplePreparation, strategy=sequencingStrategy, samples=[])

            try:
                self._sequencing_db.create_sequencing_experiment(sequencing)
                return experiment
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def add_sample(sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            self.check_experiment_access(session.user, sample.experiment_id)
            if not sample.id.strip():
                raise HTTPException(422, "Enter a sample name")
            try:
                return self._sequencing_db.add_sequencing_sample(sample)
            except LookupError as error:
                raise HTTPException(404, "Sequencing record does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        async def add_sample_file(file: Annotated[UploadFile, File()], description: Annotated[str, Form()], experiment_id: ExperimentId, sample_id: SampleId, session: Annotated[SessionData, Depends(session_manager)], upload_date: Annotated[datetime | None, Form()] = None) -> Sample:
            # Make sure the experiment exists and the caller is allowed to act on it.
            experiment = self.check_experiment_access(session.user, experiment_id)

            # The sample must belong to this experiment.
            samples = self._sequencing_db.get_sequencing_samples(experiment_id, sample_id)
            if not samples:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No sample with id = {sample_id} in experiment {experiment_id}")

            # Fall back to a random UUID if the upload came without a filename.
            filename = file.filename or str(uuid4())

            # Persist the bytes on disk/in S3 under <root>/experiment/<experiment_id>/sample/<sample_id>/<filename>.
            storage = await file_store.store(file, batch_id=experiment.batch, relative_file_path=Path("experiment", experiment_id, "sequencing", "sample", str(sample_id), filename))
            try:
                # Register the stored file in the database.
                file = file_db.store(storage, file.filename or storage.id, description, session.user.id, upload_date)
            except FileAlreadyUploaded as fau:
                # An identical file already exists: delete the just-uploaded
                # duplicate from storage and reuse the original DB record.
                await file_store.remove(storage.location)
                file = fau.existing_copy
            return self._sequencing_db.add_sequencing_sample_file(samples[0], file)

        def update_experiment(experiment_id: ExperimentId, sequencing: SequencingExperiment, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            if sequencing.experiment != experiment_id:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The path experiment_id must match general.id")

            existing = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(existing.general.responsible_person, session)
            self._require_owner_or_admin(sequencing.general.responsible_person, session)

            try:
                self._sequencing_db.update_sequencing_experiment(sequencing, None if session.user.is_admin else session.user.email)
            except LookupError as error:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Sequencing experiment {experiment_id!r} does not exist") from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def delete_experiment(experiment_id: str,session: Annotated[SessionData, Depends(session_manager)]) -> None:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            try:
                self._sequencing_db.delete_sequencing_experiment(experiment_id,None if session.user.is_admin else session.user.email)
            except LookupError as error:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Sequencing experiment {experiment_id!r} does not exist") from error


        self.add_api_route("",list_experiments,methods=[GET],response_model=list[SequencingExperiment])
        self.add_api_route("",create_experiment,methods=[POST],status_code=status.HTTP_201_CREATED)
        self.add_api_route("/{experiment_id}/samples", add_sample, methods=[POST], status_code=201)
        self.add_api_route("/{experiment_id}/samples", get_samples, methods=[GET])
        self.add_api_route("/{experiment_id}/samples/{sample_id}/files", add_sample_file, methods=[POST])
        self.add_api_route("/{experiment_id}", get_experiment,methods=[GET],response_model=SequencingExperiment)
        self.add_api_route("/{experiment_id}", update_experiment, methods=[PUT], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}", delete_experiment, methods=[DELETE], status_code=status.HTTP_204_NO_CONTENT)

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> SequencingExperiment:
        experiment = self._top_level_db.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Experiment {experiment_id!r} does not exist")
        sequencing = self._sequencing_db.get_sequencing_experiment(experiment_id)
        if sequencing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Sequencing {experiment_id!r} does not exist")
        return sequencing

    def check_experiment_access(self, user: User, experiment: ExperimentId) -> Experiment:
        experiment = self._top_level_db.get_experiment(experiment)
        if not experiment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"The experiment you are trying to access ({experiment}) does not exist!")
        if user.is_admin or experiment.responsible_person == user.id:
            return experiment
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")


    @staticmethod
    def _require_owner_or_admin(responsible_person: UserId, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")

    @staticmethod
    def _raise_integrity_error(error: IntegrityError) -> NoReturn:
        error_code = error.args[0] if error.args else None
        if error_code == 1062:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An experiment or sample file with this identifier already exists") from error
        if error_code == 1452:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The responsible user or aliquot does not exist") from error
        raise error
