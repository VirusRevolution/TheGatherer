from database.constants     import *
from database.top_level_api import TopLevelDB
from logging                import getLogger
from model.errors           import MissingUserException
from model.requests         import NewBatchRequest
from model.top_levels       import Aliquot, Batch
from model.user             import User, SessionData
from pymysql.cursors        import DictCursor

LOG            = getLogger("MariaDB/TopLevel")

class TopLevelMixin(TopLevelDB):
    """
    implements the methods defined in TopLevelDB
    """

    def _create_table_aliquots(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_ALIQUOTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                {BATCH_ID_COLUMN},
                {CREATION_TIME_COLUMN} ,
                {RESPONSIBLE_COLUMN}
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_ALIQUOTS} table created or already exists")

    def _create_table_batches(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_BATCHES} (
                {ID}            VARCHAR(64) PRIMARY KEY,
                {VIRUS}          VARCHAR(255) NOT NULL,
                {CREATION_TIME_COLUMN},
                {RESPONSIBLE_COLUMN}
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_BATCHES} table created or already exists")

    def _create_table_experiments(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_EXPERIMENTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                {NAME} VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT,
                {RESPONSIBLE_COLUMN},
                {DATE} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENTS} table created or already exists")

    def _create_table_experiment_aliquots(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_EXPERIMENT_ALIQUOTS} (
                {EXPERIMENT} VARCHAR(64) REFERENCES {TABLE_EXPERIMENTS}({ID}),
                {ALIQUOT} VARCHAR(64) REFERENCES {TABLE_ALIQUOTS}({ID}),
                PRIMARY KEY ({EXPERIMENT}, {ALIQUOT})
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENT_ALIQUOTS} table created or already exists")

    def add_aliquot(self, batch_id: str, aliquot: NewAliquotRequest) -> Aliquot:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_ALIQUOTS} ({ID}, {BATCH_ID}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (aliquot.id, batch_id, aliquot.responsible_person))
            cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_ALIQUOTS} WHERE {BATCH_ID} = %s AND {ID} = %s", (batch_id, aliquot.id))
            creation_time = cursor.fetchone()[CREATION_TIME]
            return Aliquot(id=aliquot.id, batch_id=batch_id, creation_time=creation_time, responsible_person=aliquot.responsible_person)


    def add_batch(self, batch: NewBatchRequest) -> Batch:
        responsible_user: User = self.get_user(batch.responsible_person)
        if responsible_user is None:
            raise MissingUserException(batch.responsible_person)

        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_BATCHES} ({ID}, {VIRUS}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (batch.id, batch.virus, batch.responsible_person))
            connection.commit()
            cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_BATCHES} WHERE {ID} = %s", (batch.id,))
            creation_time = cursor.fetchone()[CREATION_TIME]
            saved_batch = Batch(id=batch.id, virus=batch.virus, creation_time=creation_time, responsible_person=batch.responsible_person)
            return saved_batch

    def get_batch(self, batch_id: str) -> Batch | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES} WHERE {ID} = %s"
            cursor.execute(query, (batch_id,))
            return self._row_to_batch(cursor.fetchone())


    def list_aliquots(self, batch_id: str) -> list[Aliquot]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_ALIQUOTS} WHERE {BATCH_ID} = %s"
            cursor.execute(query, (batch_id,))
            list = []
            for row in cursor.fetchall():
                aliquot = Aliquot(id=row[ID], batch_id=row[BATCH_ID], creation_time=row[CREATION_TIME], responsible_person=row[RESPONSIBLE])
                list.append(aliquot)
            return list

    def list_batches(self) -> list[Batch]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES}"
            cursor.execute(query)
            list = []
            for row in cursor.fetchall():
                list.append(self._row_to_batch(row))
            return list


    def search_virus(self, key: str) -> list[str]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            key = f"%{key}%"
            query = f"SELECT DISTINCT {VIRUS} FROM {TABLE_BATCHES} WHERE {VIRUS} LIKE %s"
            cursor.execute(query, (key,))
            list = []
            for row in cursor.fetchall():
                list.append(row[VIRUS])
            return list

    def _row_to_batch(self, row) -> User:
        return Batch(id=row[ID], virus=row[VIRUS], creation_time=row[CREATION_TIME], responsible_person=row[RESPONSIBLE])
