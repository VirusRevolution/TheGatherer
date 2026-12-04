from database.constants import not_implemented
from model.projects import Project


class ProjectDB:

    def add_project_permission(self, project: str, permission: str) -> dict:
        not_implemented()

    def delete_permission(self, project: str, permission: str) -> dict:
        not_implemented()

    def get_project_by_permission(self, permission: str) -> list[Project]:
        not_implemented()

    def list_projects(self) -> list[Project]:
        not_implemented()