from database.constants import not_implemented
from model.projects import Project


class ProjectDB:

    def add_project_path(self, project: str, path: str):
        not_implemented()

    def get_project_by_path(self, path: str) -> list[Project]:
        not_implemented()

    def list_projects(self) -> list[Project]:
        not_implemented()