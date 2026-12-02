from logging import getLogger
from pathlib import Path

from fastapi import APIRouter, HTTPException, status, Request
from fastapi.responses import FileResponse

from constants.misc import GET

LOG = getLogger("Frontend")

class Frontend(APIRouter):

    def __init__(self):
        super().__init__()
        LOG.info("attaching /…")
        self.add_api_route(path="/{path:path}", endpoint=self._deliver_static, methods=[GET], tags=["Frontend"])

    def _deliver_static(self, path: str):
        if path == '':
            path = 'index.html'
        file = Path("../Frontend/dist",path)
        if not file.exists() and '.' not in path:
            file = Path("../Frontend/dist/index.html")

        return FileResponse(file)