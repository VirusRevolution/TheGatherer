from database.constants     import *
from database.top_level_api import TopLevelDB
from logging                import getLogger
from model.base             import Aliquot, AliquotId, Batch, BatchId, Experiment, ExperimentId
from model.errors           import MissingUserException
from model.user             import User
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
                {BATCH_REF},
                {CREATION_TIME_COLUMN} ,
                {RESPONSIBLE_REF}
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
                {RESPONSIBLE_REF}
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
                {BATCH_REF},
                {TITLE} VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT,
                {RESPONSIBLE_REF},
                {DATE} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENTS} table created or already exists")

    def _create_table_experiment_aliquots(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"CREATE TABLE IF NOT EXISTS {TABLE_EXPERIMENT_ALIQUOTS} ({EXPERIMENT_REF}, {ALIQUOT_REF}, PRIMARY KEY ({EXPERIMENT_ID}, {ALIQUOT}))"
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENT_ALIQUOTS} table created or already exists")

    def _create_table_files(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"CREATE TABLE IF NOT EXISTS {TABLE_FILES} ({ID} VARCHAR(255) NOT NULL PRIMARY KEY, {NAME} TEXT NOT NULL, {DESCRIPTION} TEXT, {CREATION_TIME_COLUMN})"
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_FILES} table created or already exists")

    def add_aliquot(self, aliquot: Aliquot) -> Aliquot:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_ALIQUOTS} ({ID}, {BATCH_ID}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (aliquot.id, aliquot.batch, aliquot.responsible_person))
            connection.commit()
            cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_ALIQUOTS} WHERE {BATCH_ID} = %s AND {ID} = %s", (aliquot.batch, aliquot.id))
            aliquot.creation_time = cursor.fetchone()[CREATION_TIME]
            return aliquot


    def add_batch(self, batch: Batch) -> Batch:
        responsible_user: User = self.get_user(batch.responsible_person)
        if responsible_user is None:
            raise MissingUserException(batch.responsible_person)

        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_BATCHES} ({ID}, {VIRUS}, {RESPONSIBLE}) VALUES (%s, %s, %s)", (batch.id, batch.virus, batch.responsible_person))
            connection.commit()
            cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_BATCHES} WHERE {ID} = %s", (batch.id,))
            batch.creation_time = cursor.fetchone()[CREATION_TIME]
            return batch

    def add_experiment(self, experiment: Experiment) -> Experiment:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_EXPERIMENTS} ({ID}, {BATCH_ID}, {TITLE}, {DESCRIPTION}, {RESPONSIBLE}) VALUES (%s, %s, %s, %s, %s)", (experiment.id, experiment.batch, experiment.title, experiment.description, experiment.responsible_person))
            connection.commit()
            cursor.execute(f"SELECT {DATE} FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s", (experiment.id,))
            experiment.date = cursor.fetchone()[DATE]

            self.link_experiment(experiment.id, experiment.aliquots)

            return experiment

    def get_batch(self, batch_id: BatchId) -> Batch | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES} WHERE {ID} = %s"
            cursor.execute(query, (batch_id,))
            return self._row_to_batch(cursor.fetchone())

    def get_experiment(self, experiment_id: ExperimentId) -> Experiment | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
            cursor.execute(query, (experiment_id,))
            return self._row_to_experiment(cursor.fetchone())

    def list_aliquots(self, batch_id: BatchId) -> list[Aliquot]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_ALIQUOTS} WHERE {BATCH_ID} = %s"
            cursor.execute(query, (batch_id,))
            list = []
            for row in cursor.fetchall():
                aliquot = Aliquot(id=row[ID], batch=row[BATCH_ID], responsible_person=row[RESPONSIBLE], creation_time=row[CREATION_TIME])
                list.append(aliquot)
            return list

    def link_experiment(self, experiment: ExperimentId, aliquots: list[AliquotId]):
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            for aliquot in aliquots:
                cursor.execute(f"INSERT IGNORE INTO {TABLE_EXPERIMENT_ALIQUOTS} ({EXPERIMENT_ID}, {ALIQUOT}) VALUES (%s, %s)", (experiment, aliquot))
            connection.commit()

    def list_batches(self) -> list[Batch]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES}"
            cursor.execute(query)
            list = []
            for row in cursor.fetchall():
                list.append(self._row_to_batch(row))
            return list

    def list_experiments(self, batch_id: BatchId, aliquot_id: AliquotId) -> list[Experiment]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"""SELECT * FROM {TABLE_EXPERIMENTS}
                            LEFT JOIN {TABLE_EXPERIMENT_ALIQUOTS} ON {TABLE_EXPERIMENTS}.{ID} = {TABLE_EXPERIMENT_ALIQUOTS}.{EXPERIMENT_ID}
                        WHERE {BATCH_ID} = %s AND {ALIQUOT} = %s"""
            cursor.execute(query, (batch_id, aliquot_id))
            list = []
            for row in cursor.fetchall():
                experiment = self._row_to_experiment(row)
                experiment.aliquots.append(row[ALIQUOT])
                list.append(experiment)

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

    def _row_to_experiment(self, row) -> Experiment:
        return Experiment(id=row[ID], batch=row[BATCH_ID], title=row[TITLE], description=row[DESCRIPTION], responsible_person=row[RESPONSIBLE], date=row[DATE], aliquots=[])
