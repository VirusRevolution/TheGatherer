from fastapi import APIRouter, Depends, HTTPException, status
from constants.misc import DELETE, GET, POST, PUT
from database.infection_api import InfectionExperimentDB
from model.infection import InfectionBatchDetails, Sample
from model.user import SessionData
from pymysql.err import IntegrityError
from session.manager import SessionManager
from typing import Annotated

class InfectionExperimentAPI(APIRouter):

    def __init__(self, session_manager: SessionManager, infection_experiments: InfectionExperimentDB):
        super().__init__()
        self.infection_experiments = infection_experiments



        def add_sample(experiment_id: str, sample: Sample, session: Annotated[SessionData, Depends(session_manager)]) -> Sample:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            aliquots = {experiment.general.aliquot_id, *(item.aliquot_id for item in experiment.samples)}
            if sample.aliquot_id is None or sample.aliquot_id not in aliquots:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "The aliquot is not linked to this experiment.")
            owner = None if session.user.is_admin else session.user.id
            if not self.infection_experiments.add_infection_sample(experiment_id, sample, owner):
                raise HTTPException(status.HTTP_409_CONFLICT, "The sample could not be added for this batch and aliquot.")
            return sample



        #self.add_api_route("/batches/{batch_id}", list_batches, methods=[GET])
        self.add_api_route("/{experiment_id}/samples", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)



    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")   