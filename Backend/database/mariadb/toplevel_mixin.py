from database.constants     import *
from database.top_level_api import TopLevelDB
from logging                import getLogger
from model.errors           import MissingUserException
from model.requests         import NewBatchRequest
from model.top_levels       import Batch
from model.user             import User, SessionData
from pymysql.cursors        import DictCursor

LOG            = getLogger("MariaDB/TopLevel")

class TopLevelMixin(TopLevelDB):


    def add_batch(self, batch: NewBatchRequest) -> Batch:
        responsible_user: User = self.get_user(batch.responsible_person)
        if responsible_user is None:
            raise MissingUserException(batch.responsible_person)

        try:
            with self.connection.cursor(cursor=DictCursor) as cursor:
                cursor.execute(f"INSERT INTO {TABLE_BATCHES} ({ID}, {VIRUS}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (batch.id, batch.virus, batch.responsible_person))
                cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_BATCHES} WHERE {ID} = %s", (batch.id,))
                creation_time = cursor.fetchone()[CREATION_TIME]

            saved_batch = Batch(id=batch.id, virus=batch.virus, creation_time=creation_time, responsible_person=batch.responsible_person)
            self.connection.commit()
            return saved_batch
        except Exception:
            self.connection.rollback()
            raise

    """
    implements the methods defined in TopLevelDB
    """
    def list_batches(self) -> list[Batch]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES}"
            cursor.execute(query)
            list = []
            for row in cursor.fetchall():
                batch = Batch(id=row[ID], virus=row[VIRUS], creation_time=row[CREATION_TIME], responsible_person=row[RESPONSIBLE])
                list.append(batch)
            return list