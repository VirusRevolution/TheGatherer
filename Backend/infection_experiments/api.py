from fastapi import APIRouter, Depends, HTTPException, status
from constants.misc import DELETE, GET, POST, PUT
from database.infection_api import InfectionExperimentDB
from database.top_level_api import TopLevelDB
from model.base import BatchId, Experiment, ExperimentId
from model.infection import InfectionBatchDetails, Sample
from model.user import SessionData
from pymysql.err import IntegrityError
from session.manager import SessionManager
from typing import Annotated

class InfectionExperimentAPI(APIRouter):

    def __init__(self, session_manager: SessionManager, infection_experiments: InfectionExperimentDB, top_levels: TopLevelDB):
        super().__init__()
        self.infection_experiments = infection_experiments
        self.top_levels = top_levels



        def add_sample(experiment_id: ExperimentId, sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.responsible_person, session)
            if not self.infection_experiments.add_infection_sample(experiment_id, sample, session.user.id):
                raise HTTPException(status.HTTP_409_CONFLICT, "The sample could not be added for this batch and aliquot.")
            return sample

        def get_batch_details(batch_id: BatchId, session: Annotated[SessionData, Depends(session_manager)]) -> InfectionBatchDetails:
            batch = self.infection_experiments.get_batch_details(batch_id)
            if batch is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"No batch data for id = {batch_id}")
            return batch

        def get_samples(experiment_id: ExperimentId, session: Annotated[SessionData, Depends(session_manager)]) -> list[Sample]:
            return self.infection_experiments.list_samples(experiment_id)


        def save_batch_details(batch_id: BatchId, details: InfectionBatchDetails, session: Annotated[SessionData, Depends(session_manager)]) -> InfectionBatchDetails:
            batch = self.infection_experiments.get_batch_details(batch_id)
            if batch:
                raise HTTPException(status.HTTP_409_CONFLICT, f"Batch details for Batch {batch_id} already present!")
            batch = self.top_levels.get_batch(batch_id)
            if not batch:
                raise HTTPException(status.HTTP_412_PRECONDITION_FAILED, f"Unknown batch: {batch_id}!")
            self._require_owner_or_admin(batch.responsible_person, session)
            return self.infection_experiments.create_infection_batch(details)


        self.add_api_route("/batch/{batch_id}", get_batch_details, methods=[GET])
        self.add_api_route("/batch/{batch_id}", save_batch_details, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/experiment/{experiment_id}", get_samples, methods=[GET])
        self.add_api_route("/experiment/{experiment_id}", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)

    def _get_experiment_or_404(self, experiment_id: ExperimentId) -> Experiment:
        experiment = self.top_levels.get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND,f"Failed to find experiment {experiment_id}")
        return experiment

    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")   