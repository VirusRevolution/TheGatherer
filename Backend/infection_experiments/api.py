from constants.misc         import GET, POST, PUT
from database.file_api      import FileDB
from database.infection_api import InfectionExperimentDB
from database.top_level_api import TopLevelDB
from datetime               import datetime
from fastapi                import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from filestore.filestore    import FileStore
from model.base             import BatchId, Experiment, ExperimentId, SampleId
from model.errors           import FileAlreadyUploaded
from model.infection        import BatchDetails, Sample
from model.user             import SessionData
from pathlib                import Path
from session.manager        import SessionManager
from typing                 import Annotated
from uuid                   import uuid4

class InfectionExperimentAPI(APIRouter):

    def __init__(self, session_manager: SessionManager, file_db: FileDB, infection_experiments: InfectionExperimentDB, top_levels: TopLevelDB, store: FileStore):
        super().__init__()
        self.infection_experiments = infection_experiments
        self.top_levels = top_levels
        self.storage = store
        self.file_db = file_db

        def add_sample(experiment_id: ExperimentId, sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if not self.infection_experiments.add_infection_sample(experiment_id, sample, session.user.id):
                raise HTTPException(status.HTTP_409_CONFLICT, "The sample could not be added for this batch and aliquot.")
            return sample

        def get_batch_details(batch_id: BatchId, session: Annotated[SessionData, Depends(session_manager)]) -> BatchDetails:
            batch = self.infection_experiments.get_batch_details(batch_id)
            if batch is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No batch data for id = {batch_id}")
            return batch

        def get_samples(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> list[Sample]:
            return self.infection_experiments.list_infection_samples(experiment_id)


        def save_batch_details(batch_id: BatchId, details: BatchDetails, session: Annotated[SessionData, Depends(session_manager)]) -> BatchDetails:
            batch = self.infection_experiments.get_batch_details(batch_id)
            if batch:
                raise HTTPException(status.HTTP_409_CONFLICT, f"Batch details for Batch {batch_id} already present!")
            batch = self.top_levels.get_batch(batch_id)
            if not batch:
                raise HTTPException(status.HTTP_412_PRECONDITION_FAILED, f"Unknown batch: {batch_id}!")
            self._require_owner_or_admin(batch.responsible_person, session)
            return self.infection_experiments.create_infection_batch(details)

        def update_batch_details(batch_id: BatchId, details: BatchDetails, session: Annotated[SessionData, Depends(session_manager)]) -> BatchDetails:
            batch = self.top_levels.get_batch(batch_id)
            if batch is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "Experiment not found")
            self._require_owner_or_admin(batch.responsible_person, session)
            if details.batch_id != batch_id:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Parent experiment cannot be changed")
            try:
                return self.infection_experiments.update_infection_batch(details)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "Infection details not found") from error

        def update_sample(experiment_id: ExperimentId, sample_id: int, sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if sample.experiment_id != experiment_id or sample.id != sample_id:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Sample ID and technique cannot be changed")
            try:
                return self.infection_experiments.update_infection_sample(sample)
            except LookupError as error:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "Infection sample not found") from error

        async def add_sample_file(file: Annotated[UploadFile, File()], description: Annotated[str, Form()], experiment_id: ExperimentId, sample_id: str, session: Annotated[SessionData, Depends(session_manager)], upload_date: Annotated[datetime | None, Form()] = None) -> Sample:
            # The sample id arrives as a path parameter (string), so validate that it is numeric.
            try:
                sample_id = int(sample_id)
            except ValueError:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT,f"Expected sample id to be integer, received {sample_id}")
            # Make sure the experiment exists and the caller is allowed to act on it.
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            # The sample must belong to this experiment.
            sample = self.infection_experiments.get_infection_sample(sample_id, experiment_id)
            if not sample:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No sample with id = {sample_id} in experiment {experiment_id}")
            # Fall back to a random UUID if the upload came without a filename.
            filename = file.filename or str(uuid4())
            # Persist the bytes on disk/in S3 under <root>/experiment/<experiment_id>/sample/<sample_id>/<filename>.
            storage = await self.storage.store(file, batch_id=experiment.batch, relative_file_path=Path("experiment", experiment_id, "infection", "samples", sample.sample_code, filename))
            try:
                # Register the stored file in the database.
                file = self.file_db.store(storage, file.filename or storage.id, description, session.user.id, upload_date)
            except FileAlreadyUploaded as fau:
                # An identical file already exists: delete the just-uploaded
                # duplicate from storage and reuse the original DB record.
                await self.storage.remove(storage.location)
                file = fau.existing_copy
            # Link the file to the sample and return the updated sample.
            return self.infection_experiments.add_infection_sample_file(sample, file)

        self.add_api_route("/batch/{batch_id}", get_batch_details, methods=[GET])
        self.add_api_route("/batch/{batch_id}", save_batch_details, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/batch/{batch_id}", update_batch_details, methods=[PUT])
        self.add_api_route("/experiment/{experiment_id}", get_samples, methods=[GET])
        self.add_api_route("/experiment/{experiment_id}", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/experiment/{experiment_id}/sample/{sample_id}", update_sample, methods=[PUT])
        self.add_api_route("/experiment/{experiment_id}/sample/{sample_id}", add_sample_file, methods=["POST"], )

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> Experiment:
        experiment = self.top_levels.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND,f"Failed to find experiment {experiment_id}")
        return experiment

    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")   