from fastapi import APIRouter, Depends, HTTPException, status
from constants.misc import DELETE, GET, POST, PUT
from database.infection_api import InfectionExperimentDB
from model.infection import InfectionBatch, InfectionBatchDetails, InfectionExperiment, InfectionExperimentWrite, SampleInformation
from model.user import SessionData
from pymysql.err import IntegrityError
from session.manager import SessionManager
from typing import Annotated

class InfectionExperimentAPI(APIRouter):

    def __init__(self, session_manager: SessionManager, infection_experiments: InfectionExperimentDB):
        super().__init__()
        self.infection_experiments = infection_experiments

        def list_batches(batch_id: str, session: Annotated[SessionData, Depends(session_manager)]) -> list[InfectionBatch]:
            return self.infection_experiments.list_infection_batches(batch_id)

        def create_batch(batch_id: str, details: InfectionBatchDetails, session: Annotated[SessionData, Depends(session_manager)]) -> InfectionBatch:
            if not session.user.is_admin:
                raise HTTPException(status.HTTP_403_FORBIDDEN, "Only administrators can create infection batches.")
            try:
                batch = InfectionBatch(**details.model_dump(), batch_number=batch_id, batch_id=batch_id)
                return self.infection_experiments.create_infection_batch(batch)
            except IntegrityError as error:
                if error.args[0] == 1062:
                    raise HTTPException(status.HTTP_409_CONFLICT, "Infection batch details already exist for this batch.") from error
                if error.args[0] == 1452:
                    raise HTTPException(status.HTTP_404_NOT_FOUND, "The parent batch does not exist.") from error
                raise

        def list_experiments(session: Annotated[SessionData, Depends(session_manager)]) -> list[InfectionExperiment]:
            responsible_person = (None if session.user.is_admin else session.user.id)
            return self.infection_experiments.list_infection_experiments(responsible_person)

        def get_experiment(experiment_id: str, session: Annotated[SessionData, Depends(session_manager)]) -> InfectionExperiment:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            return experiment

        def create_experiment(experiment: InfectionExperimentWrite, session: Annotated[SessionData, Depends(session_manager)]) -> InfectionExperiment:
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            self.infection_experiments.create_infection_experiment(experiment)
            return self._get_experiment_or_404(experiment.general.id)            

        def add_sample(experiment_id: str, sample: SampleInformation, session: Annotated[SessionData, Depends(session_manager)]) -> SampleInformation:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            aliquots = {experiment.general.aliquot_id, *(item.aliquot_id for item in experiment.samples)}
            if sample.aliquot_id is None or sample.aliquot_id not in aliquots:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "The aliquot is not linked to this experiment.")
            owner = None if session.user.is_admin else session.user.id
            if not self.infection_experiments.add_infection_sample(experiment_id, sample, owner):
                raise HTTPException(status.HTTP_409_CONFLICT, "The sample could not be added for this batch and aliquot.")
            return sample

        def update_experiment(experiment_id: str, experiment: InfectionExperimentWrite, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            if experiment.general.id != experiment_id:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The path experiment_id must match general.id")
            existing = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(existing.general.responsible_person, session)
            self._require_owner_or_admin(experiment.general.responsible_person, session)

            try:
                self.infection_experiments.update_infection_experiment(experiment, None if session.user.is_admin else session.user.id)
            except LookupError as error:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Infection experiment {experiment_id!r} does not exist") from error

        def delete_experiment(experiment_id: str, session: Annotated[SessionData, Depends(session_manager)]) -> None:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(experiment.general.responsible_person, session)
            try:
                self.infection_experiments.delete_infection_experiment(experiment_id, None if session.user.is_admin else session.user.id)
            except LookupError as error:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Infection experiment {experiment_id!r} does not exist") from error

        self.add_api_route("/batches/{batch_id}", list_batches, methods=[GET])
        self.add_api_route("/batches/{batch_id}", create_batch, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("", list_experiments, methods=[GET])
        self.add_api_route("", create_experiment, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/{experiment_id}/samples", add_sample, methods=[POST], status_code=status.HTTP_201_CREATED)
        self.add_api_route("/{experiment_id}", get_experiment, methods=[GET])
        self.add_api_route("/{experiment_id}", update_experiment, methods=[PUT], status_code=status.HTTP_204_NO_CONTENT)
        self.add_api_route("/{experiment_id}", delete_experiment, methods=[DELETE], status_code=status.HTTP_204_NO_CONTENT)

    def _get_experiment_or_404(self, experiment_id: str) -> InfectionExperiment:
        experiment = self.infection_experiments.get_infection_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Infection experiment {experiment_id!r} does not exist")
        return experiment

    @staticmethod
    def _require_owner_or_admin(responsible_person: str, session: SessionData) -> None:
        if not session.user.is_admin and session.user.id != responsible_person:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Only the responsible person or an admin may access this experiment")   