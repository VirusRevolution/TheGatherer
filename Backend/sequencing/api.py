from constants.misc import DELETE, GET, POST, PUT
from fastapi import APIRouter, Depends, HTTPException, status
from model.sequencing import SequencingExperiment
from model.user import SessionData
from pymysql.err import IntegrityError
from session.manager import SessionManager
from typing import Annotated, NoReturn
from database.sequencing import SequencingDB


class SequencingAPI(APIRouter):
    def __init__(
        self, session_manager: SessionManager, sequencing_db: SequencingDB
    ):
        super().__init__()
        self._sequencing_db = sequencing_db

        def list_experiments(
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> list[SequencingExperiment]:
            responsible_person = (
                None if session.user.is_admin else session.user.email
            )
            return self._sequencing_db.list_sequencing_experiments(
                responsible_person
            )

        def get_experiment(
            experiment_id: str,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> SequencingExperiment:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(
                experiment.general.responsible_person, session
            )
            return experiment

        def create_experiment(
            experiment: SequencingExperiment,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> SequencingExperiment:
            self._require_owner_or_admin(
                experiment.general.responsible_person, session
            )
            try:
                self._sequencing_db.create_sequencing_experiment(experiment)
            except IntegrityError as error:
                self._raise_integrity_error(error)
            return experiment

        def update_experiment(
            experiment_id: str,
            experiment: SequencingExperiment,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> None:
            if experiment.general.id != experiment_id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="The path experiment_id must match general.id",
                )

            existing = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(
                existing.general.responsible_person, session
            )
            self._require_owner_or_admin(
                experiment.general.responsible_person, session
            )

            try:
                self._sequencing_db.update_sequencing_experiment(
                    experiment,
                    None if session.user.is_admin else session.user.email,
                )
            except LookupError as error:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Sequencing experiment {experiment_id!r} does not exist",
                ) from error
            except IntegrityError as error:
                self._raise_integrity_error(error)

        def delete_experiment(
            experiment_id: str,
            session: Annotated[SessionData, Depends(session_manager)],
        ) -> None:
            experiment = self._get_experiment_or_404(experiment_id)
            self._require_owner_or_admin(
                experiment.general.responsible_person, session
            )
            try:
                self._sequencing_db.delete_sequencing_experiment(
                    experiment_id,
                    None if session.user.is_admin else session.user.email,
                )
            except LookupError as error:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Sequencing experiment {experiment_id!r} does not exist",
                ) from error

        self.add_api_route(
            "",
            list_experiments,
            methods=[GET],
            response_model=list[SequencingExperiment],
        )
        self.add_api_route(
            "",
            create_experiment,
            methods=[POST],
            status_code=status.HTTP_201_CREATED,
            response_model=SequencingExperiment,
        )
        self.add_api_route(
            "/{experiment_id}",
            get_experiment,
            methods=[GET],
            response_model=SequencingExperiment,
        )
        self.add_api_route(
            "/{experiment_id}",
            update_experiment,
            methods=[PUT],
            status_code=status.HTTP_204_NO_CONTENT,
        )
        self.add_api_route(
            "/{experiment_id}",
            delete_experiment,
            methods=[DELETE],
            status_code=status.HTTP_204_NO_CONTENT,
        )

    def _get_experiment_or_404(self, experiment_id: str) -> SequencingExperiment:
        experiment = self._sequencing_db.get_sequencing_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sequencing experiment {experiment_id!r} does not exist",
            )
        return experiment

    @staticmethod
    def _require_owner_or_admin(
        responsible_person: str, session: SessionData
    ) -> None:
        if not session.user.is_admin and session.user.email != responsible_person:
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
                detail="An experiment or sample file with this identifier already exists",
            ) from error
        if error_code == 1452:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="The responsible user or aliquot does not exist",
            ) from error
        raise error
