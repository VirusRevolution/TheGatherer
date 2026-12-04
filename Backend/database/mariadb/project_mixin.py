from database.constants    import *
from database.project_api  import ProjectDB
from logging               import getLogger
from model.projects        import Project
from pymysql.cursors       import DictCursor

LOG            = getLogger("MariaDB/Project")

class ProjectMixin(ProjectDB):

    def _create_table_project_paths(self):
        with self.connection.cursor() as cursor:
            sql = f"""
                    CREATE TABLE IF NOT EXISTS {TABLE_PROJECT_PATHS} (
                        {PROJECT} VARCHAR(255),
                        {PATH}    VARCHAR(255),
                        PRIMARY KEY ({PROJECT}, {PATH})
                    )"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_USERS} table created or already exists")


    def add_project_path(self, project: str, path: str):
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"INSERT INTO {TABLE_PROJECT_PATHS} ({PROJECT}, {PATH}) VALUES (%s, %s)"
            values = (project, path)
            cursor.execute(query, values)

            return {
                "project":project,
                "path":path
            }

    def get_project_by_path(self, path: str) -> list[Project]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_PROJECT_PATHS} WHERE path = %s"
            cursor.execute(query,(path, ))
            map = {}
            for row in cursor.fetchall():
                name = row[PROJECT]
                path = row[PATH]
                project = map.get(name, None)
                if project is None:
                    map[name] = Project(name=name, paths=[path])
                else:
                    project.paths.append(path)

            return list(map.values())

    def list_projects(self) -> list[Project]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_PROJECT_PATHS}")
            map = {}
            for row in cursor.fetchall():
                name = row[PROJECT]
                path = row[PATH]
                project = map.get(name, None)
                if project is None:
                    map[name] = Project(name=name, paths=[path])
                else:
                    project.paths.append(path)

            return list(map.values())
