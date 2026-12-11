import traceback

from database.constants import *
from database.sequencing_api import SequencingDB
from logging import getLogger
from model.base import UserId
from model.sequencing import (
    GeneralInformation,
    SampleFile,
    SampleInformation,
    SamplePreparation,
    SequencingExperiment,
    SequencingStrategy,
)
from pymysql.cursors import DictCursor

LOG = getLogger("MariaDB/Sequencing")


class SequencingMixin(SequencingDB):

    def _create_sequencing_tables(self) -> None:
        statements = (
            f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_EXPERIMENTS} ({ID} VARCHAR(64) PRIMARY KEY, {TITLE} VARCHAR(255) NOT NULL, {DESCRIPTION} TEXT NOT NULL, {RESPONSIBLE_REF}, {DATE} TIMESTAMP NOT NULL)",
            f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_PREPARATIONS} ({EXPERIMENT_REF}, {EXTRACTION_METHOD} TEXT NOT NULL, {LIBRARY_PREP} TEXT NOT NULL, PRIMARY KEY ({EXPERIMENT_ID}))",
            f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_STRATEGIES} ({EXPERIMENT_REF}, {SEQUENCER} VARCHAR(255) NOT NULL, {NOTES} TEXT, {R1} DOUBLE NOT NULL, {R2} DOUBLE NOT NULL, {I1} DOUBLE NOT NULL, {I2} DOUBLE NOT NULL, PRIMARY KEY ({EXPERIMENT_ID}))",
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLES} (
                {ID} BIGINT AUTO_INCREMENT PRIMARY KEY,
                {EXPERIMENT_REF},
                {NUMBER} INT,
                {SAMPLE_ID} VARCHAR(255),
                {RUN_ID} INT,
                {HOST_SPECIES} VARCHAR(255),
                {VIRUS_SPECIES} VARCHAR(255),
                {VIRUS_STRAIN} VARCHAR(255),
                {TREATMENT_GENOTYPE} VARCHAR(255),
                {HOST_TISSUE_CELL_TYPE} VARCHAR(255),
                {MOI} DOUBLE,
                {AGE} DOUBLE,                
                {MATERIAL_TYPE} VARCHAR(255),
                {CONCENTRATION} DOUBLE,
                {TOTAL_VOLUME} DOUBLE,
                {RATIO_260_280} DOUBLE,
                {RATIO_260_230} DOUBLE,
                {ALIQUOT_REF},
                {NOTES} TEXT
            )""",
            f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLE_FILES} ({EXPERIMENT_REF}, {HASH} CHAR(32) NOT NULL, {NAME} VARCHAR(255) NOT NULL, {DESCRIPTION} TEXT, {CREATION_TIME_COLUMN}, PRIMARY KEY ({EXPERIMENT_ID}, {HASH}))"
        )
        connection = self.connection()
        with connection.cursor() as cursor:
            for statement in statements:
                cursor.execute(statement)
        connection.commit()
        LOG.debug("Sequencing tables created or already exist")

    def create_sequencing_experiment(self, experiment: SequencingExperiment) -> None:
        general = experiment.general
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_EXPERIMENTS} ({ID}, {TITLE}, {DESCRIPTION}, {RESPONSIBLE}, {DATE}) VALUES (%s, %s, %s, %s, %s)", (general.id, general.title, general.description, general.responsible_person, general.date))
                self._insert_experiment_details(cursor, experiment)
            connection.commit()
        except Exception as e:
            LOG.error("Failed to insert sequencing experiment:")
            connection.rollback()
            traceback.print_exc()
            raise

    def get_sequencing_experiment(self, experiment_id: str) -> SequencingExperiment | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            return self._load_sequencing_experiment(cursor, experiment_id)

    def list_sequencing_experiments(self, responsible_person: UserId | None = None) -> list[SequencingExperiment]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"SELECT {ID} FROM {TABLE_SEQUENCING_EXPERIMENTS}"
            params = ()
            if responsible_person is not None:
                query += f" WHERE {RESPONSIBLE} = %s"
                params = (responsible_person,)
            query += f" ORDER BY {ID}"
            cursor.execute(query, params)
            experiment_ids = [row[ID] for row in cursor.fetchall()]
            experiments = []
            for experiment_id in experiment_ids:
                experiment = self._load_sequencing_experiment(cursor, experiment_id)
                if experiment is None:
                    raise LookupError(f"Sequencing experiment {experiment_id!r} disappeared while listing")
                experiments.append(experiment)
            return experiments

    def update_sequencing_experiment(self, experiment: SequencingExperiment, responsible_person: UserId | None = None) -> None:
        general = experiment.general
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"SELECT 1 FROM {TABLE_SEQUENCING_EXPERIMENTS} WHERE {ID} = %s"
                params = (general.id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query + " FOR UPDATE", params)
                if cursor.fetchone() is None:
                    raise LookupError(f"Sequencing experiment {general.id!r} does not exist")

                cursor.execute(f"UPDATE {TABLE_SEQUENCING_EXPERIMENTS} SET {TITLE} = %s, {DESCRIPTION} = %s, {RESPONSIBLE} = %s, {DATE} = %s WHERE {ID} = %s", (general.title, general.description, general.responsible_person, general.date, general.id),)
                self._delete_experiment_details(cursor, general.id)
                self._insert_experiment_details(cursor, experiment)
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def delete_sequencing_experiment(self, experiment_id: str, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"DELETE FROM {TABLE_SEQUENCING_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment_id,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query, params)
                if cursor.rowcount == 0:
                    raise LookupError(f"Sequencing experiment {experiment_id!r} does not exist")
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def _insert_experiment_details(self, cursor, experiment: SequencingExperiment) -> None:
        experiment_id = experiment.general.id
        preparation = experiment.preparation
        strategy = experiment.strategy
        cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_PREPARATIONS} ({EXPERIMENT_ID}, {EXTRACTION_METHOD}, {LIBRARY_PREP}) VALUES (%s, %s, %s)", (experiment_id, preparation.extraction_method, preparation.library_preparation, ))
        cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_STRATEGIES}   ({EXPERIMENT_ID}, {SEQUENCER}, {NOTES}, {R1}, {R2}, {I1}, {I2}) VALUES (%s, %s, %s, %s, %s, %s, %s)", ( experiment_id, strategy.sequencer, strategy.notes, strategy.r1, strategy.r2, strategy.i1, strategy.i2))

        for sample in experiment.samples:
            cursor.execute(
                f"""
                INSERT INTO {TABLE_SEQUENCING_SAMPLES} (
                    {EXPERIMENT_ID}, {NUMBER}, {SAMPLE_ID}, {RUN_ID}, {HOST_SPECIES}, {VIRUS_SPECIES}, {VIRUS_STRAIN}, {TREATMENT_GENOTYPE}, {HOST_TISSUE_CELL_TYPE}, {MOI}, {AGE}, {MATERIAL_TYPE}, {CONCENTRATION}, {TOTAL_VOLUME}, {RATIO_260_280}, {RATIO_260_230}, {ALIQUOT}, {NOTES}
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    experiment_id,
                    sample.number,
                    sample.sample_id,
                    sample.run_id,
                    sample.host_species,
                    sample.virus_species,
                    sample.virus_strain,
                    sample.treatment_genotype,
                    sample.host_tissue_cell_type,
                    sample.moi,
                    sample.age,
                    sample.material_type,
                    sample.concentration_ng_per_ul,
                    sample.total_volume_ul,
                    sample.ratio_260_280,
                    sample.ratio_260_230,
                    sample.aliquot.id if sample.aliquot is not None else None,
                    sample.notes,
                ),
            )

        for sample_file in experiment.sample_files:
            cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_SAMPLE_FILES} ({EXPERIMENT_ID}, {HASH}, {NAME}, {DESCRIPTION}, {CREATION_TIME}) VALUES (%s, %s, %s, %s, %s)", (experiment_id, sample_file.file_hash, sample_file.file_name, sample_file.info, sample_file.file_date))

    def _delete_experiment_details(self, cursor, experiment_id: str) -> None:
        for table in (TABLE_SEQUENCING_SAMPLES, TABLE_SEQUENCING_SAMPLE_FILES, TABLE_SEQUENCING_PREPARATIONS, TABLE_SEQUENCING_STRATEGIES):
            cursor.execute(f"DELETE FROM {table} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))

    def _load_sequencing_experiment(self, cursor, experiment_id: str) -> SequencingExperiment | None:
        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_EXPERIMENTS} WHERE {ID} = %s", (experiment_id,))
        general_row = cursor.fetchone()
        if general_row is None:
            return None

        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s",(experiment_id,))
        preparation_row = cursor.fetchone()
        if preparation_row is None:
            raise RuntimeError(f"Sequencing experiment {experiment_id!r} has no preparation record")

        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_STRATEGIES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
        strategy_row = cursor.fetchone()
        if strategy_row is None:
            raise RuntimeError(f"Sequencing experiment {experiment_id!r} has no strategy record")

        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID} ", (experiment_id,))
        sample_rows = cursor.fetchall()
        samples = []
        for row in sample_rows:
            samples.append(
                SampleInformation(
                    number=row[NUMBER],
                    sample_id=row[SAMPLE_ID],
                    run_id=row[RUN_ID],
                    host_species=row[HOST_SPECIES],
                    virus_species=row[VIRUS_SPECIES],
                    virus_strain=row[VIRUS_STRAIN],
                    treatment_genotype=row[TREATMENT_GENOTYPE],
                    host_tissue_cell_type=row[HOST_TISSUE_CELL_TYPE],
                    moi=row[MOI],
                    age=row[AGE],
                    material_type=row[MATERIAL_TYPE],
                    concentration_ng_per_ul=row[CONCENTRATION],
                    total_volume_ul=row[TOTAL_VOLUME],
                    ratio_260_280=row[RATIO_260_280],
                    ratio_260_230=row[RATIO_260_230],
                    aliquot=row[ALIQUOT],
                    notes=row[NOTES],
                )
            )

        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_SAMPLE_FILES} WHERE experiment_id = %s ORDER BY file_hash ", (experiment_id,))
        sample_files = [
            SampleFile( hash=row[HASH], file_name=row[NAME], info=row[DESCRIPTION], file_date=row[CREATION_TIME])
            for row in cursor.fetchall()
        ]

        return SequencingExperiment(
            general=GeneralInformation(id=general_row[ID], title=general_row[TITLE], description=general_row[DESCRIPTION], responsible_person=general_row[RESPONSIBLE], date=general_row[DATE]),
            preparation=SamplePreparation(extraction_method=preparation_row[EXTRACTION_METHOD], library_preparation=preparation_row[LIBRARY_PREP]),
            samples=samples,
            sample_files=sample_files,
            strategy=SequencingStrategy(sequencer=strategy_row[SEQUENCER], notes=strategy_row[NOTES], r1=strategy_row[R1], r2=strategy_row[R2], i1=strategy_row[I1], i2=strategy_row[I2]),
        )
