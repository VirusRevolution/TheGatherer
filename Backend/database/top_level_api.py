from database.constants import not_implemented
from fastapi            import APIRouter
from model.requests     import NewBatchRequest
from model.top_levels   import Batch



class TopLevelDB(APIRouter):

    def add_batch(self, batch: NewBatchRequest) -> Batch:
        not_implemented()

    def list_batches(self) -> list[Batch]:
        not_implemented()

    def search_virus(self, key: str) -> list[str]:
        not_implemented()