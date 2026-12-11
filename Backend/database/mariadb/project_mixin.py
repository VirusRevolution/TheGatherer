from database.constants    import *
from database.project_api  import ProjectDB
from logging               import getLogger
from model.projects        import Project
from pymysql.cursors       import DictCursor

LOG            = getLogger("MariaDB/Project")

class ProjectMixin(ProjectDB):

    def _create_table_project_paths(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
                    CREATE TABLE IF NOT EXISTS {TABLE_PROJECT_PERMISSIONS} (
                        {PROJECT} VARCHAR(255),
                        {PERMISSION} VARCHAR(255),
                        PRIMARY KEY ({PROJECT}, {PERMISSION})
                    )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_USERS} table created or already exists")


    def add_project_permission(self, project: str, permission: str) -> dict:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"INSERT INTO {TABLE_PROJECT_PERMISSIONS} ({PROJECT}, {PERMISSION}) VALUES (%s, %s)"
            values = (project, permission)
            cursor.execute(query, values)

            return {
                "project":project,
                "path":permission
            }

    def delete_permission(self, project: str, permission: str) -> dict:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"DELETE FROM {TABLE_PROJECT_PERMISSIONS} WHERE {PROJECT} = %s AND {PERMISSION} = %s"
            values = (project, permission)
            cursor.execute(query, values)

            return {
                "project":project,
                "path":permission
            }

    def get_project_by_permission(self, permission: str) -> list[Project]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_PROJECT_PERMISSIONS} WHERE {PERMISSION} = %s"
            cursor.execute(query, (permission,))
            map = {}
            for row in cursor.fetchall():
                name = row[PROJECT]
                permission = row[PERMISSION]
                project = map.get(name, None)
                if project is None:
                    map[name] = Project(name=name, permissions=[permission])
                else:
                    project.paths.append(permission)

            return list(map.values())

    def list_projects(self) -> list[Project]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_PROJECT_PERMISSIONS}")
            map = {}
            for row in cursor.fetchall():
                name = row[PROJECT]
                permission = row[PERMISSION]
                project = map.get(name, None)
                if project is None:
                    map[name] = Project(name=name, permissions=[permission])
                else:
                    project.permissions.append(permission)

            return list(map.values())
