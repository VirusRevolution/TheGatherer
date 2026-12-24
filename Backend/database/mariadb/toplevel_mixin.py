from database.constants     import *
from database.mariadb.update import save_row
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

    def update_batch(self, batch: Batch) -> Batch | None:
        if self.get_user(batch.responsible_person) is None:
            raise MissingUserException(batch.responsible_person)

        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                cursor.execute(f"SELECT {CREATION_TIME} FROM {TABLE_BATCHES} WHERE {ID} = %s FOR UPDATE", (batch.id,))
                row = cursor.fetchone()
                if row is not None:
                    cursor.execute(f"UPDATE {TABLE_BATCHES} SET {VIRUS} = %s, {RESPONSIBLE} = %s WHERE {ID} = %s", (batch.virus, batch.responsible_person, batch.id))
            connection.commit()
        except Exception:
            connection.rollback()
            raise

        if row is None:
            return None
        batch.creation_time = row[CREATION_TIME]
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

    def update_experiment(self, experiment: Experiment) -> Experiment:
        if self.get_user(experiment.responsible_person) is None:
            raise MissingUserException(experiment.responsible_person)
        save_row(self.connection(), TABLE_EXPERIMENTS,
                 {ID: experiment.id, BATCH_ID: experiment.batch},
                 {TITLE: experiment.title, DESCRIPTION: experiment.description, RESPONSIBLE: experiment.responsible_person})
        return next(item for item in self.list_experiments(experiment.batch) if item.id == experiment.id)

    def get_batch(self, batch_id: BatchId) -> Batch | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES} WHERE {ID} = %s"
            cursor.execute(query, (batch_id,))
            row = cursor.fetchone()
            return self._row_to_batch(row) if row is not None else None

    def get_experiment(self, experiment_id: ExperimentId) -> Experiment | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
            cursor.execute(query, (experiment_id,))
            row = cursor.fetchone()
            return self._row_to_experiment(row) if row is not None else None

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

    def list_experiments(self, batch_id: BatchId, aliquot_id: AliquotId | None = None) -> list[Experiment]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"""SELECT experiment.*, links.{ALIQUOT} FROM {TABLE_EXPERIMENTS} experiment
                            LEFT JOIN {TABLE_EXPERIMENT_ALIQUOTS} links ON experiment.{ID} = links.{EXPERIMENT_ID}
                        WHERE experiment.{BATCH_ID} = %s"""
            params = (batch_id,)
            if aliquot_id is not None:
                query += f" AND links.{ALIQUOT} = %s"
                params += (aliquot_id,)
            cursor.execute(query, params)
            experiments = {}
            for row in cursor.fetchall():
                experiment = experiments.get(row[ID])
                if experiment is None:
                    experiment = self._row_to_experiment(row)
                    experiments[row[ID]] = experiment
                if row[ALIQUOT] is not None:
                    experiment.aliquots.append(row[ALIQUOT])
            return list(experiments.values())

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
