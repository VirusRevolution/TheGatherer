from database.top_level_api import TopLevelDB
from model.top_levels       import Batch
from config.config         import config
from database.constants    import *
from database.user_api      import UserDB
from logging               import getLogger
from model.user            import User, SessionData
from pymysql.cursors       import DictCursor

LOG            = getLogger("MariaDB/TopLevel")

class TopLevelMixin(TopLevelDB):


    """
    implements the methods defined in TopLevelDB
    """
    def list_batches(self) -> list[Batch]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES}"
            cursor.execute(query)
            list = []
            for row in cursor.fetchall():
                responsible = self.get_user(row[RESPONSIBLE])
                batch = Batch(id=row[ID], virus=row[VIRUS], creation_time=row[CREATION_TIME], responsible_person=responsible)
                list.append(batch)
            return list

    def add_batch(self, batch: Batch) -> Batch:
        responsible_user = batch.responsible_person
        try:
            with self.connection.cursor(cursor=DictCursor) as cursor:
                if responsible_user in config.admin_users:
                    cursor.execute(f"INSERT INTO {TABLE_USERS} ({USER_ID}, {NAME}) VALUES (%s, %s) " f"ON DUPLICATE KEY UPDATE {USER_ID} = {USER_ID}", (responsible_user, responsible_user),)
                cursor.execute(f"INSERT INTO {TABLE_BATCHES} ({ID}, {VIRUS}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (batch.id, batch.virus, responsible_user), )
                cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_BATCHES} WHERE {ID} = %s", (batch.id,), )
                creation_time = cursor.fetchone()[CREATION_TIME]

            saved_batch = Batch(id=batch.id, virus=batch.virus, creation_time=creation_time, responsible_person=responsible_user)
            self.connection.commit()
            return saved_batch
        except Exception:
            self.connection.rollback()
            raise