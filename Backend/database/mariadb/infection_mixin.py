from logging import getLogger
from database.constants    import *
from database.infection_api import InfectionExperimentDB
from model.base import UserId
from model.infection import GeneralInformation, InfectionBatch, InfectionExperiment, InfectionExperimentWrite, SampleFile, SampleInformation
from pymysql.cursors import DictCursor

LOG = getLogger("MariaDB/Infection")

class InfectionExperimentMixin(InfectionExperimentDB):

    def _create_infection_tables(self):
        self._create_infection_batches_table()
        self._create_infection_general_info_table()
        self._create_infection_sample_information_table()
        self._create_infection_sample_files_table()

    def _create_infection_batches_table(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_BATCHES} (
                {BATCH_NUMBER} VARCHAR(255) PRIMARY KEY,
                {BATCH_REF},
                {BATCH_PREP_DATE} DATETIME,
                {CELL_CULTURE_PASSAGE} VARCHAR(255),
                {MATERIAL_TYPE} VARCHAR(255),
                {MATERIAL_VOLUME} INT, # mililiter
                {PHYSICAL_STATE} VARCHAR(255),
                {RECONSTITUTION_METHOD} TEXT,
                {CULTURE_MEDIUM} VARCHAR(255),
                {ANTIBIOTICS} TEXT,
                {TITER} DOUBLE, 
                {STORAGE_SPEC} TEXT,
                {CONTAMINATION} TEXT,
                {TREATMENT} TEXT,
                {IDENTITY_METHODS} TEXT,
                {NOTES} TEXT
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_INFECTION_BATCHES} table created or already exists")

    def _create_infection_general_info_table(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_EXPERIMENTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                {ALIQUOT_REF},
                {TITLE} VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT NOT NULL,
                {RESPONSIBLE_REF},
                {DATE} TIMESTAMP NOT NULL
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_INFECTION_EXPERIMENTS} table created or already exists")

    def _create_infection_sample_information_table(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_SAMPLES} (
                {ID} BIGINT AUTO_INCREMENT PRIMARY KEY,
                {ALIQUOT_REF},
                {EXPERIMENT_REF},
                {BATCH_REF},
                sample_code VARCHAR(255) NOT NULL,
                virus_name VARCHAR(255) NOT NULL,
                virus_strain VARCHAR(255),
                virus_species VARCHAR(255),
                virus_genus VARCHAR(255),
                virus_family VARCHAR(255),
                virus_order VARCHAR(255),
                host_name VARCHAR(255),
                propagation_type VARCHAR(255),
                propagation_substrate VARCHAR(255),
                propagation_incubation VARCHAR(255),
                propagation_expected_effect VARCHAR(255),
                providing_institution VARCHAR(255),
                providing_date DATETIME,
                reference_doi VARCHAR(255),
                {NOTES} TEXT
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_INFECTION_SAMPLES} table created or already exists")

    def _create_infection_sample_files_table(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_SAMPLE_FILES} (
                {EXPERIMENT_REF},
                {HASH} CHAR(32) NOT NULL,
                {NAME} VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT,
                {DATE} TIMESTAMP NOT NULL,
                PRIMARY KEY ({EXPERIMENT_ID}, {HASH})
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_INFECTION_SAMPLE_FILES} table created or already exists")

    @staticmethod
    def _infection_batch_from_row(row: dict) -> InfectionBatch:
        for column in (MATERIAL_VOLUME, TITER):
            if row[column] is not None:
                row[column] = str(row[column])
        return InfectionBatch.model_validate(row)

    def list_infection_batches(self, batch_id: str) -> list[InfectionBatch]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_INFECTION_BATCHES} WHERE {BATCH_ID} = %s ORDER BY {BATCH_NUMBER}",(batch_id,),)
            return [self._infection_batch_from_row(row) for row in cursor.fetchall()]

    def create_infection_batch(self, batch: InfectionBatch) -> InfectionBatch:
        data = batch.model_dump()
        columns = ", ".join(data)
        values = ", ".join(f"%({column})s" for column in data)
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                cursor.execute(f"INSERT INTO {TABLE_INFECTION_BATCHES} ({columns}) VALUES ({values})", data)
                cursor.execute(f"SELECT * FROM {TABLE_INFECTION_BATCHES} WHERE {BATCH_NUMBER} = %s",(batch.batch_number,),)
                created = self._infection_batch_from_row(cursor.fetchone())
            connection.commit()
            return created
        except Exception:
            connection.rollback()
            raise

    def create_infection_experiment(self, experiment: InfectionExperimentWrite) -> None:
        sql = f"INSERT INTO {TABLE_INFECTION_EXPERIMENTS} ({ID}, {TITLE}, {DESCRIPTION}, {RESPONSIBLE}, {DATE}, {ALIQUOT}) VALUES (%(id)s, %(title)s, %(description)s, %(responsible_person)s, %(date)s, %(aliquot_id)s)"
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, experiment.general.model_dump())
                self._insert_infection_experiment_details(cursor, experiment)
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def _insert_infection_experiment_details(self, cursor, experiment: InfectionExperimentWrite) -> None:
        experiment_id = experiment.general.id
        for table, records in ((TABLE_INFECTION_SAMPLES, experiment.samples),(TABLE_INFECTION_SAMPLE_FILES, experiment.sample_files),):
            if not records: continue
            rows = [record.model_dump() | {"experiment_id": experiment_id} for record in records]

            columns = ", ".join(rows[0])
            values = ", ".join(f"%({column})s" for column in rows[0])
            sql = f"INSERT INTO {table} ({columns}) VALUES ({values})"
            cursor.executemany(sql, rows)

    def add_infection_sample(self, experiment_id: str, sample: SampleInformation, owner: UserId | None) -> bool:
        data = sample.model_dump()
        columns = ", ".join(data)
        values = ", ".join(f"%({column})s" for column in data)
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"""
                    INSERT INTO {TABLE_INFECTION_SAMPLES} ({EXPERIMENT_ID}, {columns})
                    SELECT e.id, {values}
                    FROM {TABLE_INFECTION_EXPERIMENTS} AS e
                    JOIN {TABLE_ALIQUOTS} AS a ON a.id = %(aliquot_id)s
                    JOIN {TABLE_INFECTION_BATCHES} AS b ON b.{BATCH_NUMBER} = %(batch_id)s
                        AND b.{BATCH_ID} = a.{BATCH_ID}
                    WHERE e.id = %({EXPERIMENT_ID})s
                        AND (%(owner)s IS NULL OR e.{RESPONSIBLE} = %(owner)s)
                """, data | {EXPERIMENT_ID: experiment_id, "owner": owner})
                inserted = cursor.rowcount == 1
            connection.commit()
            return inserted
        except Exception:
            connection.rollback()
            raise

    def get_infection_experiment(self, experiment_id: str) -> InfectionExperiment | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_INFECTION_EXPERIMENTS} WHERE {ID} = %s",(experiment_id,),)
            general = cursor.fetchone()
            if general is not None:
                return self._load_infection_experiment(cursor, general)
            return None

    def list_infection_experiments(self, responsible_person: UserId | None = None) -> list[InfectionExperiment]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_INFECTION_EXPERIMENTS}"
            params = ()
            if responsible_person is not None:
                query += f" WHERE {RESPONSIBLE} = %s"
                params = (responsible_person,)
            cursor.execute(query + f" ORDER BY {ID}", params)
            return [self._load_infection_experiment(cursor, general) for general in cursor.fetchall()]

    def _load_infection_experiment(self, cursor, general: dict) -> InfectionExperiment:
        params = (general[ID],)
        cursor.execute(f"SELECT * FROM {TABLE_INFECTION_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID}", params,)
        samples = [SampleInformation.model_validate(row) for row in cursor.fetchall()]
        cursor.execute(
            f"""
            SELECT * FROM {TABLE_INFECTION_BATCHES}
            WHERE {BATCH_NUMBER} IN (
                SELECT {BATCH_ID} FROM {TABLE_INFECTION_SAMPLES} WHERE {EXPERIMENT_ID} = %s
            )
            ORDER BY {BATCH_NUMBER}
            """,
            params,
        )
        batches = [self._infection_batch_from_row(row) for row in cursor.fetchall()]

        cursor.execute(
            f"""
            SELECT {HASH} AS `hash`, {NAME}, {DESCRIPTION}, {DATE}
            FROM {TABLE_INFECTION_SAMPLE_FILES}
            WHERE {EXPERIMENT_ID} = %s ORDER BY {HASH}
            """,
            params,
        )
        return InfectionExperiment(general=GeneralInformation.model_validate(general), batches=batches, samples=samples, sample_files=[SampleFile.model_validate(row) for row in cursor.fetchall()]) 

    def update_infection_experiment(self, experiment: InfectionExperimentWrite, responsible_person: UserId | None = None,) -> None:
        general = experiment.general
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = (f"SELECT 1 FROM {TABLE_INFECTION_EXPERIMENTS} " f"WHERE {ID} = %s")
                params = (general.id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query + " FOR UPDATE", params,)
                if cursor.fetchone() is None:
                    raise LookupError(f"Infection experiment {general.id!r} does not exist")

                cursor.execute(
                    f"""
                    UPDATE {TABLE_INFECTION_EXPERIMENTS}
                    SET title = %s, {DESCRIPTION} = %s,
                        {RESPONSIBLE} = %s, {DATE} = %s
                    WHERE {ID} = %s
                    """,
                    (general.title, general.description, general.responsible_person, general.date, general.id,),
                )
                cursor.execute(f"DELETE FROM {TABLE_INFECTION_SAMPLES} WHERE {EXPERIMENT_ID} = %s",(general.id,),)
                cursor.execute(f"DELETE FROM {TABLE_INFECTION_SAMPLE_FILES} WHERE {EXPERIMENT_ID} = %s",(general.id,),)
                self._insert_infection_experiment_details(cursor, experiment)
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def delete_infection_experiment(self, experiment_id: str, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"DELETE FROM {TABLE_INFECTION_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment_id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query, params)
                if cursor.rowcount == 0:
                    raise LookupError(f"Infection experiment {experiment_id!r} does not exist")
            connection.commit()
        except Exception:
            connection.rollback()
            raise