from database.constants     import *
from database.mariadb.update import save_row
from database.infection_api import InfectionExperimentDB
from logging                import getLogger
from model.base             import BatchId, ExperimentId, File, UserId
from model.infection        import BatchDetails, Propagation, Sample, Virus
from pymysql                import IntegrityError
from pymysql.cursors        import DictCursor

LOG = getLogger("MariaDB/Infection")

class InfectionExperimentMixin(InfectionExperimentDB):

    def _create_infection_tables(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            self._create_infection_batches_details_table(cursor)
            self._create_infection_sample_table(cursor)
            self._create_infection_sample_files_table(cursor)
        connection.commit()

    def _create_infection_batches_details_table(self, cursor):
        sql = f"""CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_BATCHES} (
            {BATCH_REF},
            {BATCH_NUMBER} VARCHAR(255),
            {BATCH_PREP_DATE} DATETIME,
            {CELL_CULTURE_PASSAGE} VARCHAR(255),
            {MATERIAL_TYPE} VARCHAR(255),
            {MATERIAL_VOLUME} INT, # mililiter
            {PHYS_STATE} VARCHAR(255),
            {RECONST_METHOD} TEXT,
            {CULTURE_MEDIUM} VARCHAR(255),
            {ANTIBIOTICS} TEXT,
            {TITER} DOUBLE, 
            {STORAGE_SPEC} TEXT,
            {CONTAMINATION} TEXT,
            {TREATMENT} TEXT,
            {IDENTITY_METHODS} TEXT,
            {NOTES} TEXT,
            PRIMARY KEY ({BATCH_ID})
        )"""
        cursor.execute(sql)
        LOG.debug(f"{TABLE_INFECTION_BATCHES} table created or already exists")


    def _create_infection_sample_table(self, cursor):
        sql = f"""
        CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_SAMPLES} (
            {ID} BIGINT AUTO_INCREMENT PRIMARY KEY,
            {EXPERIMENT_REF},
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
            {REF_DOI} VARCHAR(255),
            {NOTES} TEXT
        )"""
        cursor.execute(sql)
        LOG.debug(f"{TABLE_INFECTION_SAMPLES} table created or already exists")

    def _create_infection_sample_files_table(self, cursor):
        sql = f"CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_SAMPLE_FILES} ({SAMPLE_REF_INF}, {FILE_REF}, PRIMARY KEY ({SAMPLE}, {FILE}))"
        cursor.execute(sql)
        LOG.debug(f"{TABLE_INFECTION_SAMPLE_FILES} table created or already exists")


    def list_infection_batches(self, batch_id: str) -> list[BatchDetails]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_INFECTION_BATCHES} WHERE {BATCH_ID} = %s ORDER BY {BATCH_NUMBER}",(batch_id,),)
            return [self._infection_batch_from_row(row) for row in cursor.fetchall()]

    def create_infection_batch(self, batch: BatchDetails) -> BatchDetails:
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

    @staticmethod
    def _infection_sample_values(sample: Sample) -> dict:
        data = sample.model_dump(exclude={ID, "files"})
        data.update({f"propagation_{key}": value for key, value in data.pop('propagation').items()})
        data.update({f"virus_{key}": value for key, value in data.pop(VIRUS).items()})
        return data

    def add_infection_sample(self, experiment_id: str, sample: Sample, owner: UserId | None) -> Sample:
        data = self._infection_sample_values(sample)
        columns = ", ".join(data)
        values = ", ".join(f"%({column})s" for column in data)
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"INSERT INTO {TABLE_INFECTION_SAMPLES} ({columns}) VALUES ({values})", data)
                sample.id = cursor.lastrowid
            connection.commit()
            return sample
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

    def update_infection_batch(self, batch: BatchDetails) -> BatchDetails:
        save_row(self.connection(), TABLE_INFECTION_BATCHES, {BATCH_ID: batch.batch_id}, batch.model_dump(exclude={BATCH_ID}))
        return self.get_batch_details(batch.batch_id)

    def update_infection_sample(self, sample: Sample) -> Sample:
        data = self._infection_sample_values(sample)
        del data[EXPERIMENT_ID]
        save_row(self.connection(), TABLE_INFECTION_SAMPLES, {ID: sample.id, EXPERIMENT_ID: sample.experiment_id}, data)
        return self.get_infection_sample(sample.id, sample.experiment_id)

    def get_batch_details(self, batch_id: BatchId) -> BatchDetails | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_INFECTION_BATCHES} WHERE {BATCH_ID} = %s"
            cursor.execute(query, (batch_id,))
            if cursor.rowcount < 1:
                return None
            return self._infection_batch_from_row(cursor.fetchone())

    def list_infection_samples(self, experiment_id: ExperimentId) -> list[Sample]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_INFECTION_SAMPLES} WHERE {EXPERIMENT_ID} = %s"
            cursor.execute(query, (experiment_id,))

            samples = [ self._infection_sample_from_row(row) for row in cursor.fetchall() ]

            return self._load_sample_files(cursor, samples)

    def _load_sample_files(self, cursor, samples: list[Sample]):
        if len(samples):
            sample_map = { sample.id: sample for sample in samples }
            marks = ', '.join([ '%s'] * len(samples))
            query = f"SELECT * FROM {TABLE_INFECTION_SAMPLE_FILES} WHERE {SAMPLE} IN ({marks})"
            cursor.execute(query, [s.id for s in samples])
            for row in cursor.fetchall():
                sample = sample_map[row[SAMPLE]]
                sample.files.append(row[FILE])

        return samples

    def get_infection_sample(self, sample_id: int, experiment_id: ExperimentId) -> Sample | None:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_INFECTION_SAMPLES} WHERE {ID} = %s AND {EXPERIMENT_ID} = %s"
            cursor.execute(query, (sample_id, experiment_id))
            if cursor.rowcount < 1:
                return None
            sample = self._infection_sample_from_row(cursor.fetchone())
            return self._load_sample_files(cursor, [sample])[0]

    def add_infection_sample_file(self, sample: Sample, file: File) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                # no need to update FILE with its existing value
                query = f"INSERT IGNORE INTO {TABLE_INFECTION_SAMPLE_FILES} ({SAMPLE}, {FILE}) VALUES (%s, %s)"
                cursor.execute(query, (sample.id, file.id))
                connection.commit()
                sample.files.append(file.id)
                return sample
        except Exception:
            connection.rollback()
            raise



    @staticmethod
    def _infection_batch_from_row(row: dict) -> BatchDetails:
        for column in (MATERIAL_VOLUME, TITER):
            if row[column] is not None:
                row[column] = str(row[column])
        return BatchDetails.model_validate(row)

    @staticmethod
    def _infection_sample_from_row(row: dict) -> Sample:
        virus_data = { k[6:]: v for (k,v) in row.items() if k.startswith('virus_')}
        row[VIRUS] = Virus.model_validate(virus_data)

        prop_data = { k[12:]: v for (k,v) in row.items() if k.startswith('propagation_')}
        row['propagation'] = Propagation.model_validate(prop_data)

        return Sample.model_validate(row)