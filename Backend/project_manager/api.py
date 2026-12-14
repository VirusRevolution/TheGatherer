from fastapi              import APIRouter, Depends, HTTPException, status
from constants.misc       import DELETE, GET, POST
from database.project_api import ProjectDB
from model.requests       import AddPermissionRequest, DeletePermissionRequest
from model.user           import SessionData
from session.manager      import SessionManager
from typing               import Annotated



class ProjectManager(APIRouter):

    def __init__(self, session_manager: SessionManager, project_db: ProjectDB):
        super().__init__()
        self._project_db = project_db

        async def add_permission(session: Annotated[SessionData, Depends(session_manager)], request: AddPermissionRequest):
            self._check_allowed('add_permission', session)
            return self._project_db.add_project_permission(request.project, request.permission)


        async def delete_permission(session: Annotated[SessionData, Depends(session_manager)], request: DeletePermissionRequest):
            self._check_allowed('drop_permission', session)
            return self._project_db.delete_permission(request.project, request.permission)


        async def list_projects(session: Annotated[SessionData, Depends(session_manager)]):
            self._check_allowed('list_projects', session)
            return self._project_db.list_projects()

        self.add_api_route("",            list_projects,     methods=[GET])
        self.add_api_route("/permission", add_permission,    methods=[POST])
        self.add_api_route("/permission", delete_permission, methods=[DELETE])



    def _check_allowed(self, permission: str, session: SessionData):
        """
        This method can be used by any api endpoint, to check whether a certain user is allowed to access a specific api endpoint.
        See ProjectManager._list_projects(…) to learn how to use this
        :param permission:
        :param session:
        :return:
        """
        if not session.user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"You dont have the permission '{permission}'")

        if session.user.is_admin:
           return

        for project in self._project_db.get_project_by_permission(permission):
            if project.name in session.user.projects:
                return # user is part of project that belongs to permission

        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"You dont have the permission '{permission}'")

