from fastapi          import APIRouter, Depends, HTTPException, status

from database.project_api import ProjectDB
from model.user import SessionData
from session.manager  import SessionManager
from typing           import Annotated



class ProjectManager(APIRouter):

    def __init__(self, session_manager: SessionManager, project_db: ProjectDB):
        super().__init__()
        self._project_db = project_db

        async def list_projects(session: Annotated[SessionData, Depends(session_manager)]):
            return self._list_projects(session)

        self.add_api_route("",  list_projects, methods=["GET"])

    def _list_projects(self, session: SessionData):
        if session.user is None or not session.user.is_admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="You are not allowed to manage projects"
            )
        return self._project_db.list_projects()