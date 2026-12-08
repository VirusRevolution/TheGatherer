from fastapi import APIRouter

from database.infection_api import InfectionExperimentDB


class InfectionExperimentAPI(APIRouter):

    def __init__(self, infection_experiments: InfectionExperimentDB):
        super().__init__()
        self.infection_experiments = infection_experiments