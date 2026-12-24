import json, traceback
from database.constants        import *
from database.mariadb.update import save_row, update_row
from database.nanoparticle_api import NanoparticleDB
from logging                   import getLogger
from model.base                import BatchId, ExperimentId, File, UserId
from model.nanoparticle        import BatchDetails, ExperimentSetup, Sample
from pymysql.cursors           import DictCursor


LOG = getLogger("MariaDB/Nanoparticle")

class NanoparticleMixin(NanoparticleDB):
    def _create_nanoparticle_tables(self) -> None:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_BATCH_DETAILS} ({BATCH_REF}, source_group VARCHAR(255), PRIMARY KEY ({BATCH_ID}))")
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} (
                    {EXPERIMENT_REF},
                    {MEASURE_TECH} TEXT,
                    {DESCRIPTION} TEXT,
                    {LASER} TEXT,
                    {LENS} TEXT,
                    {FIBER} TEXT,
                    {FIBER_HOLDER} TEXT,
                    {POL_CONTROLLER} TEXT,
                    {FILTER} TEXT,
                    {CAM} TEXT,
                    {TEMP_SENSOR} TEXT,
                    {STAGE} TEXT,
                    {MICROSCOPE} TEXT,
                    {FIBER_TYPE} TEXT,
                    {WAVEGUIDE_FAB} TEXT,
                    {WAVEGUIDE_CHAR} TEXT,
                    {NOTES} TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID})
                )""")
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_SAMPLES} (
                    {ID} BIGINT AUTO_INCREMENT PRIMARY KEY,
                    {EXPERIMENT_REF},
                    {NAME} VARCHAR(255) NOT NULL,
                    {LABEL} VARCHAR(255),
                    {PRJ_GROUP_NUM} VARCHAR(3) NOT NULL,
                    {CONTACT} VARCHAR(255) NOT NULL,
                    {PREP_METHOD} TEXT NOT NULL,
                    {STOCK_CONCENTR} TEXT NOT NULL,
                    {OBS_VOL} INT NOT NULL,
                    {PART_PER_FRAME} INT NOT NULL,
                    {DILUTION} TEXT NOT NULL,
                    {FINAL_CONCENTR} TEXT NOT NULL,
                    {PREP_VOL} INT NOT NULL,
                    {STORAGE_TEMP} INT NOT NULL,
                    {DIAMETER} TEXT,
                    {PL_EMISSION} TEXT,
                    {SURF_LIGANDS} TEXT,
                    {PART_SIZE} TEXT,
                    {CARBOX_CONT} TEXT,
                    {TYPE} TEXT,
                    {REF_DOI} VARCHAR(255),
                    {EXPOS_TIME} INT NOT NULL,
                    {FPS} INT NOT NULL,
                    {TEMP} DECIMAL(10, 3) NOT NULL,
                    {NOTES} TEXT
                )""")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_SAMPLE_FILES} ({SAMPLE_REF_NPT}, {FILE_REF}, PRIMARY KEY ({SAMPLE}, {FILE}))")
        connection.commit()
        LOG.debug("Nanoparticle tables created or already exist")


    def _insert_experiment_setup(self, cursor, setup: ExperimentSetup) -> None:
        data    = setup.model_dump()
        columns = ", ".join(data)
        marks  = ", ".join(f"%({column})s" for column in data)
        query   = f"INSERT INTO {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} ({columns}) VALUES ({marks})"
        cursor.execute(query,data)

    def create_nanoparticle_batch(self, batch: BatchDetails) -> BatchDetails:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"INSERT INTO {TABLE_NANOPARTICLE_BATCH_DETAILS} ({BATCH_ID}, source_group) VALUES (%s, %s)", (batch.batch_id, batch.source_group))
            connection.commit()
            return batch
        except Exception:
            connection.rollback()
            raise

    def create_nanoparticle_experiment(self, experiment: ExperimentSetup) -> ExperimentSetup:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._insert_experiment_setup(cursor, experiment)
            connection.commit()
            return experiment
        except Exception:
            connection.rollback()
            traceback.print_exc()
            raise

    def get_nanoparticle_batch_details(self, batch_id: BatchId) -> BatchDetails | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_NANOPARTICLE_BATCH_DETAILS} WHERE {BATCH_ID} = %s", (batch_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return BatchDetails(batch_id=row[BATCH_ID], source_group=row["source_group"])

    def _setup_from_row(self, row: dict) -> ExperimentSetup:
        return ExperimentSetup.model_validate(row)

    def add_nanoparticle_sample(self, experiment_id: ExperimentId, sample: Sample) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                cursor.execute(f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (experiment_id,))
                if cursor.fetchone() is None:
                    raise LookupError(experiment_id)

                data = sample.model_dump()
                data.pop(ID)
                data.pop("files")

                columns = ", ".join(data)
                marks  = ", ".join(f"%({column})s" for column in data)
                query   = f"INSERT INTO {TABLE_NANOPARTICLE_SAMPLES} ({columns}) VALUES ({marks})"
                cursor.execute(query,data)
                sample.id = cursor.lastrowid
            connection.commit()
            return sample
        except Exception as ex:
            connection.rollback()
            raise

    def update_nanoparticle_sample(self, sample: Sample) -> Sample:
        save_row(self.connection(), TABLE_NANOPARTICLE_SAMPLES, {ID: sample.id, EXPERIMENT_ID: sample.experiment_id},
                 sample.model_dump(exclude={ID, EXPERIMENT_ID, "files"}))
        return self.get_nanoparticle_sample(sample.id, sample.experiment_id)

    def add_nanoparticle_sample_file(self, sample: Sample, file: File) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                # no need to update FILE with its existing value
                query = f"INSERT IGNORE INTO {TABLE_NANOPARTICLE_SAMPLE_FILES} ({SAMPLE}, {FILE}) VALUES (%s, %s)"
                cursor.execute(query, (sample.id, file.id))
                connection.commit()
                sample.files.append(file.id)
                return sample
        except Exception:
            connection.rollback()
            raise

    def delete_nanoparticle_experiment(self, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"SELECT 1 FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment_id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query + " FOR UPDATE", params)
                if cursor.fetchone() is None:
                    raise LookupError(experiment_id)

                cursor.execute(f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (experiment_id,))
                if cursor.fetchone() is None:
                    raise LookupError(experiment_id)

                cursor.execute(f"DELETE FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
                cursor.execute(f"DELETE FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def get_nanoparticle_experiment(self, experiment_id: ExperimentId) -> ExperimentSetup | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
            setup_row = cursor.fetchone()
            if setup_row is None:
                return None
            return self._setup_from_row(setup_row)

    def get_nanoparticle_sample(self, sample_id: int, experiment_id: ExperimentId) -> Sample | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {ID} = %s AND {EXPERIMENT_ID} = %s", (sample_id, experiment_id))
            row = cursor.fetchone()
            if row is None:
                return None
            sample = Sample.model_validate(row)
            cursor.execute(f"SELECT {SAMPLE}, {FILE} FROM {TABLE_NANOPARTICLE_SAMPLE_FILES} WHERE {SAMPLE} = %s", (sample_id,))
            for row in cursor.fetchall():
                sample.files.append(row[FILE])
            return sample

    def get_nanoparticle_samples(self, experiment_id: ExperimentId) -> list[Sample]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID}", (experiment_id,))
            samples = [Sample.model_validate(row) for row in cursor.fetchall()]
            if len(samples):
                sample_map = {sample.id: sample for sample in samples}
                marks     = ", ".join(["%s"] * len(sample_map))
                cursor.execute(f"SELECT {SAMPLE}, {FILE} FROM {TABLE_NANOPARTICLE_SAMPLE_FILES} WHERE {SAMPLE} IN ({marks})", tuple(sample_map))
                for row in cursor.fetchall():
                    sample_map[row[SAMPLE]].files.append(row[FILE])
            return samples

    def list_nanoparticle_experiments(self, responsible_person: UserId | None = None) -> list[ExperimentSetup]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"SELECT setup.* FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} setup JOIN {TABLE_EXPERIMENTS} experiment ON experiment.{ID} = setup.{EXPERIMENT_ID}"
            params = ()
            if responsible_person is not None:
                query += f" WHERE experiment.{RESPONSIBLE} = %s"
                params = (responsible_person,)
            cursor.execute(query + f" ORDER BY setup.{EXPERIMENT_ID}", params)
            return [ self._setup_from_row(row) for row in cursor.fetchall() ]

    def update_nanoparticle_experiment(self, experiment: ExperimentSetup, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                query = f"SELECT 1 FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment.experiment_id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                query += " FOR UPDATE"
                cursor.execute(query , params)
                if cursor.fetchone() is None:
                    raise LookupError(experiment.experiment_id)

                cursor.execute(f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (experiment.experiment_id,))
                if cursor.fetchone() is None:
                    raise LookupError(experiment.experiment_id)

                update_row(cursor, TABLE_NANOPARTICLE_EXPERIMENT_SETUP, {EXPERIMENT_ID: experiment.experiment_id},
                           experiment.model_dump(exclude={EXPERIMENT_ID}))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
