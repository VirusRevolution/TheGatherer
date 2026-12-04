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


    def list_projects(self) -> list[Project]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_PROJECT_PATHS}")
            map = {}
            for row in cursor.fetchall():
                name = row[NAME]
                path = row[PATH]
                project = map.get(name, None)
                if project is None:
                    map[name] = Project(name=name, paths=[path])
                else:
                    project.paths.append(path)

            return list(map.values())
