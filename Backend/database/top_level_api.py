from database.constants import not_implemented
from fastapi            import APIRouter
from model.requests     import NewAliquotRequest, NewBatchRequest
from model.top_levels   import Aliquot, Batch



class TopLevelDB(APIRouter):

    def add_aliquot(self, batch_id: str, aliquot: NewAliquotRequest) -> Aliquot:
        not_implemented()

    def add_batch(self, batch: NewBatchRequest) -> Batch:
        not_implemented()

    def get_batch(self, batch_id: str) -> Batch | None:
        not_implemented()

    def list_aliquots(self, batch_id: str) -> list[Aliquot]:
        not_implemented()

    def list_batches(self) -> list[Batch]:
        not_implemented()

    def search_virus(self, key: str) -> list[str]:
        not_implemented()