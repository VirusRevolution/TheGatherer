from fastapi          import APIRouter, Depends, HTTPException, status

from constants.misc import GET, POST
from database.project_api import ProjectDB
from model.requests import CreateProjectRequest
from model.user import SessionData
from session.manager  import SessionManager
from typing           import Annotated



class ProjectManager(APIRouter):

    def __init__(self, session_manager: SessionManager, project_db: ProjectDB):
        super().__init__()
        self._project_db = project_db

        async def add_project(session: Annotated[SessionData, Depends(session_manager)], new_project: CreateProjectRequest):
            return self._add_project(session, new_project)

        async def list_projects(session: Annotated[SessionData, Depends(session_manager)]):
            return self._list_projects(session)

        self.add_api_route("",    list_projects, methods=[GET])
        self.add_api_route("/add", add_project,   methods=[POST])

    def _add_project(self, session: SessionData, new_project: CreateProjectRequest):
        self._check_is_admin(session)
        self._project_db.add_project_path(new_project.name, new_project.path1)
        pass

    def _check_allowed(self, path: str, session: SessionData):
        """
        This method can be used by any api endpoint, to check whether a certain user is allowed to access a specific api endpoint.
        See ProjectManager._list_projects(…) to learn how to use this
        :param path:
        :param session:
        :return:
        """
        if not session.user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"You are not allowed to access {path}")

        if session.user.is_admin:
           return

        for project in self._project_db.get_project_by_path(path):
            if project.name in session.user.projects:
                return # user is part of project that belongs to path

        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail=f"You are not allowed to access {path}")



    def _list_projects(self, session: SessionData):
        self._check_allowed('/api/project', session)
        return self._project_db.list_projects()