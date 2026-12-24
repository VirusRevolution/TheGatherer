from database.constants import not_implemented
from fastapi            import APIRouter
from model.base         import Aliquot, AliquotId, Batch, BatchId, Experiment, ExperimentId

class TopLevelDB(APIRouter):

    def add_aliquot(self, aliquot: Aliquot) -> Aliquot:
        not_implemented()

    def add_batch(self, batch: Batch) -> Batch:
        not_implemented()

    def update_batch(self, batch: Batch) -> Batch | None:
        not_implemented()

    def add_experiment(self, experiment: Experiment) -> Experiment:
        not_implemented()

    def update_experiment(self, experiment: Experiment) -> Experiment:
        not_implemented()

    def get_batch(self, batch_id: BatchId) -> Batch | None:
        not_implemented()

    def get_experiment(self, experiment_id: ExperimentId) -> Experiment | None:
        not_implemented()

    def list_aliquots(self, batch_id: BatchId) -> list[Aliquot]:
        not_implemented()

    def list_batches(self) -> list[Batch]:
        not_implemented()

    def list_experiments(self, batch_id: BatchId, aliquot_id: AliquotId | None = None) -> list[Experiment]:
        not_implemented()

    def search_virus(self, key: str) -> list[str]:
        not_implemented()