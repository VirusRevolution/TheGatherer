import traceback

from database.constants      import *
from database.sequencing_api import SequencingDB
from logging          import getLogger
from model.base import ExperimentId, File, SampleId
from model.sequencing import Sample, SamplePreparation, SequencingExperiment, SequencingStrategy
from pymysql                import IntegrityError
from pymysql.cursors  import DictCursor

LOG = getLogger("MariaDB/Sequencing")


class SequencingMixin(SequencingDB):

    def _create_sequencing_tables(self) -> None:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_PREPARATIONS} ({EXPERIMENT_REF}, {EXTRACTION_METHOD} TEXT NOT NULL, {LIBRARY_PREP} TEXT NOT NULL, PRIMARY KEY ({EXPERIMENT_ID}))")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_STRATEGIES}   ({EXPERIMENT_REF}, {SEQUENCER} VARCHAR(255) NOT NULL, {NOTES} TEXT, {R1} DOUBLE NOT NULL, {R2} DOUBLE NOT NULL, {I1} DOUBLE NOT NULL, {I2} DOUBLE NOT NULL, PRIMARY KEY ({EXPERIMENT_ID}))")
            cursor.execute(f"""CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLES} (
                    {ID} VARCHAR(255) PRIMARY KEY,
                    {EXPERIMENT_REF},
                    {NUMBER} INT,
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
                    {NOTES} TEXT)""")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLE_FILES} ({SAMPLE_REF_SEQ}, {FILE_REF}, PRIMARY KEY ({SAMPLE}, {FILE}))")
        connection.commit()
        LOG.debug("Sequencing tables created or already exist")

    def create_sequencing_experiment(self, experiment: SequencingExperiment) -> SequencingExperiment:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                self._insert_experiment_details(cursor, experiment)
            connection.commit()
            return experiment
        except Exception:
            LOG.error("Failed to insert sequencing experiment:")
            connection.rollback()
            traceback.print_exc()
            raise

    def add_sequencing_sample(self, sample: Sample) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT 1 FROM {TABLE_SEQUENCING_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (sample.experiment,),)
                if cursor.fetchone() is None:
                    raise LookupError(sample.experiment)
                self._insert_samples(cursor, sample.experiment, [sample])
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return sample

    def get_sequencing_samples(self, experiment: ExperimentId, sample_id: SampleId | None = None) -> list[Sample]:
        connection = self.connection()
        samples    = []
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_SEQUENCING_SAMPLES} WHERE {EXPERIMENT_ID} = %s"
            args  = (experiment,)
            if sample_id is not None:
                query += f" AND {ID} = %s"
                args  += (sample_id,)
            cursor.execute(query + f" ORDER BY {ID}", args)
            sample_rows = cursor.fetchall()
            for row in sample_rows:
                samples.append(
                    Sample(
                        id=row[ID],
                        experiment=experiment,
                        number=row[NUMBER],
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
                        notes=row[NOTES],
                        files=[]
                    )
                )
            if len(samples):
                sample_map = {sample.id: sample for sample in samples}
                marks     = ", ".join(["%s"] * len(sample_map))
                cursor.execute(f"SELECT {SAMPLE}, {FILE} FROM {TABLE_SEQUENCING_SAMPLE_FILES} WHERE {SAMPLE} IN ({marks})", tuple(sample_map))
                for row in cursor.fetchall():
                    sample_map[row[SAMPLE]].files.append(row[FILE])                
        return samples

    def add_sequencing_sample_file(self, sample: Sample, file: File) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                # no need to update FILE with its existing value
                query = f"INSERT IGNORE INTO {TABLE_SEQUENCING_SAMPLE_FILES} ({SAMPLE}, {FILE}) VALUES (%s, %s)"
                cursor.execute(query, (sample.id, file.id))
                connection.commit()
                sample.files.append(file.id)
                return sample
        except Exception:
            connection.rollback()
            raise

    def get_sequencing_experiment(self, experiment: ExperimentId) -> SequencingExperiment | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            return self._load_sequencing_experiment(cursor, experiment)


    def _insert_experiment_details(self, cursor, sequencing: SequencingExperiment) -> None:
        preparation = sequencing.preparation
        strategy    = sequencing.strategy
        # TODO: add handlers for duplicate keys
        cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_PREPARATIONS} ({EXPERIMENT_ID}, {EXTRACTION_METHOD}, {LIBRARY_PREP}) VALUES (%s, %s, %s)", (sequencing.experiment, preparation.extraction_method, preparation.library_preparation,))
        cursor.execute(f"INSERT INTO {TABLE_SEQUENCING_STRATEGIES}   ({EXPERIMENT_ID}, {SEQUENCER}, {NOTES}, {R1}, {R2}, {I1}, {I2}) VALUES (%s, %s, %s, %s, %s, %s, %s)", (sequencing.experiment, strategy.sequencer, strategy.notes, strategy.r1, strategy.r2, strategy.i1, strategy.i2))

        self._insert_samples(cursor, sequencing.experiment, sequencing.samples)

    def _insert_samples(self, cursor, experiment_id: str, samples: list[Sample]) -> None:
        for sample in samples:
            cursor.execute(
                f"""
                INSERT INTO {TABLE_SEQUENCING_SAMPLES} (
                    {ID}, {EXPERIMENT_ID}, {NUMBER}, {RUN_ID}, {HOST_SPECIES}, {VIRUS_SPECIES}, {VIRUS_STRAIN}, {TREATMENT_GENOTYPE}, {HOST_TISSUE_CELL_TYPE}, {MOI}, {AGE}, {MATERIAL_TYPE}, {CONCENTRATION}, {TOTAL_VOLUME}, {RATIO_260_280}, {RATIO_260_230}, {NOTES}
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    sample.id,
                    experiment_id,
                    sample.number,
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
                    sample.notes,
                ),
            )

    def _delete_experiment_details(self, cursor, experiment_id: str) -> None:
        for table in (TABLE_SEQUENCING_SAMPLES, TABLE_SEQUENCING_SAMPLE_FILES, TABLE_SEQUENCING_PREPARATIONS, TABLE_SEQUENCING_STRATEGIES):
            cursor.execute(f"DELETE FROM {table} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))

    def _load_sequencing_experiment(self, cursor, experiment_id: str) -> SequencingExperiment | None:
        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s",(experiment_id,))
        preparation_row = cursor.fetchone()
        if preparation_row is None:
            return None

        cursor.execute(f"SELECT * FROM {TABLE_SEQUENCING_STRATEGIES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
        strategy_row = cursor.fetchone()
        if strategy_row is None: # this should not happen
            raise RuntimeError(f"Sequencing experiment {experiment_id!r} has no strategy record")

        cursor.execute(f"SELECT {ID} FROM {TABLE_SEQUENCING_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID} ", (experiment_id,))
        samples = [ row[ID] for row in cursor.fetchall()]

        return SequencingExperiment(
            experiment=experiment_id,
            preparation=SamplePreparation(extraction_method=preparation_row[EXTRACTION_METHOD], library_preparation=preparation_row[LIBRARY_PREP]),
            strategy=SequencingStrategy(sequencer=strategy_row[SEQUENCER], notes=strategy_row[NOTES], r1=strategy_row[R1], r2=strategy_row[R2], i1=strategy_row[I1], i2=strategy_row[I2]),
            samples=samples,
        )
