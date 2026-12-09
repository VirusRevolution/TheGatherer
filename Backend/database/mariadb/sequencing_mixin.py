from database.constants import *
from database.sequencing import SequencingDB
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
from model.top_levels import Aliquot, Batch
from pymysql.cursors import DictCursor

LOG = getLogger("MariaDB/Sequencing")


class SequencingMixin(SequencingDB):
    def _create_sequencing_tables(self) -> None:
        statements = (
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_EXPERIMENTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT NOT NULL,
                {RESPONSIBLE},
                {DATE} TIMESTAMP NOT NULL
            )""",
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_PREPARATIONS} (
                experiment_id VARCHAR(64) PRIMARY KEY
                    REFERENCES {TABLE_SEQUENCING_EXPERIMENTS}({ID})
                    ON DELETE CASCADE,
                extraction_method TEXT NOT NULL,
                library_preparation TEXT NOT NULL
            )""",
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_STRATEGIES} (
                experiment_id VARCHAR(64) PRIMARY KEY
                    REFERENCES {TABLE_SEQUENCING_EXPERIMENTS}({ID})
                    ON DELETE CASCADE,
                sequencer VARCHAR(255) NOT NULL,
                notes TEXT,
                r1 DOUBLE NOT NULL,
                r2 DOUBLE NOT NULL,
                i1 DOUBLE NOT NULL,
                i2 DOUBLE NOT NULL
            )""",
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLES} (
                sample_row_id BIGINT AUTO_INCREMENT PRIMARY KEY,
                experiment_id VARCHAR(64) NOT NULL
                    REFERENCES {TABLE_SEQUENCING_EXPERIMENTS}({ID})
                    ON DELETE CASCADE,
                number INT,
                sample_id VARCHAR(255),
                run_id INT,
                host_species VARCHAR(255),
                virus_species VARCHAR(255),
                virus_strain VARCHAR(255),
                treatment_genotype VARCHAR(255),
                host_tissue_cell_type VARCHAR(255),
                moi DOUBLE,
                age_timepoint_value DOUBLE,
                age_timepoint_unit VARCHAR(64),
                material_type VARCHAR(255),
                concentration_ng_per_ul DOUBLE,
                total_volume_ul DOUBLE,
                ratio_260_280 DOUBLE,
                ratio_260_230 DOUBLE,
                aliquot_id VARCHAR(64)
                    REFERENCES {TABLE_ALIQUOTS}({ID}),
                notes TEXT
            )""",
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SEQUENCING_SAMPLE_FILES} (
                experiment_id VARCHAR(64) NOT NULL
                    REFERENCES {TABLE_SEQUENCING_EXPERIMENTS}({ID})
                    ON DELETE CASCADE,
                file_hash CHAR(32) NOT NULL,
                file_name VARCHAR(255) NOT NULL,
                info TEXT,
                file_date TIMESTAMP NOT NULL,
                PRIMARY KEY (experiment_id, file_hash)
            )""",
        )
        with self.connection.cursor() as cursor:
            for statement in statements:
                cursor.execute(statement)
        self.connection.commit()
        LOG.debug("Sequencing tables created or already exist")

    def create_sequencing_experiment(self, experiment: SequencingExperiment) -> None:
        general = experiment.general
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    f"""
                    INSERT INTO {TABLE_SEQUENCING_EXPERIMENTS}
                        ({ID}, title, {DESCRIPTION}, responsible_person, {DATE})
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        general.id,
                        general.title,
                        general.description,
                        general.responsible_person,
                        general.date,
                    ),
                )
                self._insert_experiment_details(cursor, experiment)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

    def get_sequencing_experiment(
        self, experiment_id: str
    ) -> SequencingExperiment | None:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            return self._load_sequencing_experiment(cursor, experiment_id)

    def list_sequencing_experiments(
        self, responsible_person: UserId | None = None
    ) -> list[SequencingExperiment]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT {ID} FROM {TABLE_SEQUENCING_EXPERIMENTS}"
            params = ()
            if responsible_person is not None:
                query += " WHERE responsible_person = %s"
                params = (responsible_person,)
            query += f" ORDER BY {ID}"
            cursor.execute(
                query,
                params,
            )
            experiment_ids = [row[ID] for row in cursor.fetchall()]
            experiments = []
            for experiment_id in experiment_ids:
                experiment = self._load_sequencing_experiment(cursor, experiment_id)
                if experiment is None:
                    raise LookupError(
                        f"Sequencing experiment {experiment_id!r} disappeared while listing"
                    )
                experiments.append(experiment)
            return experiments

    def update_sequencing_experiment(
        self,
        experiment: SequencingExperiment,
        responsible_person: UserId | None = None,
    ) -> None:
        general = experiment.general
        try:
            with self.connection.cursor() as cursor:
                query = (
                    f"SELECT 1 FROM {TABLE_SEQUENCING_EXPERIMENTS} "
                    f"WHERE {ID} = %s"
                )
                params = (general.id,)
                if responsible_person is not None:
                    query += " AND responsible_person = %s"
                    params += (responsible_person,)
                cursor.execute(
                    query + " FOR UPDATE",
                    params,
                )
                if cursor.fetchone() is None:
                    raise LookupError(
                        f"Sequencing experiment {general.id!r} does not exist"
                    )

                cursor.execute(
                    f"""
                    UPDATE {TABLE_SEQUENCING_EXPERIMENTS}
                    SET title = %s, {DESCRIPTION} = %s, responsible_person = %s,
                        {DATE} = %s
                    WHERE {ID} = %s
                    """,
                    (
                        general.title,
                        general.description,
                        general.responsible_person,
                        general.date,
                        general.id,
                    ),
                )
                self._delete_experiment_details(cursor, general.id)
                self._insert_experiment_details(cursor, experiment)
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

    def delete_sequencing_experiment(
        self, experiment_id: str, responsible_person: UserId | None = None
    ) -> None:
        try:
            with self.connection.cursor() as cursor:
                query = f"DELETE FROM {TABLE_SEQUENCING_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment_id,)
                if responsible_person is not None:
                    query += " AND responsible_person = %s"
                    params += (responsible_person,)
                cursor.execute(query, params)
                if cursor.rowcount == 0:
                    raise LookupError(
                        f"Sequencing experiment {experiment_id!r} does not exist"
                    )
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

    def _insert_experiment_details(
        self, cursor, experiment: SequencingExperiment
    ) -> None:
        experiment_id = experiment.general.id
        preparation = experiment.preparation
        strategy = experiment.strategy
        cursor.execute(
            f"""
            INSERT INTO {TABLE_SEQUENCING_PREPARATIONS}
                (experiment_id, extraction_method, library_preparation)
            VALUES (%s, %s, %s)
            """,
            (
                experiment_id,
                preparation.extraction_method,
                preparation.library_preparation,
            ),
        )
        cursor.execute(
            f"""
            INSERT INTO {TABLE_SEQUENCING_STRATEGIES}
                (experiment_id, sequencer, notes, r1, r2, i1, i2)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                experiment_id,
                strategy.sequencer,
                strategy.notes,
                strategy.r1,
                strategy.r2,
                strategy.i1,
                strategy.i2,
            ),
        )

        for sample in experiment.samples:
            cursor.execute(
                f"""
                INSERT INTO {TABLE_SEQUENCING_SAMPLES} (
                    experiment_id, number, sample_id, run_id, host_species,
                    virus_species, virus_strain, treatment_genotype,
                    host_tissue_cell_type, moi, age_timepoint_value,
                    age_timepoint_unit, material_type, concentration_ng_per_ul,
                    total_volume_ul, ratio_260_280, ratio_260_230, aliquot_id, notes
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
                    sample.age_timepoint_value,
                    sample.age_timepoint_unit,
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
            cursor.execute(
                f"""
                INSERT INTO {TABLE_SEQUENCING_SAMPLE_FILES}
                    (experiment_id, file_hash, file_name, info, file_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    experiment_id,
                    sample_file.file_hash,
                    sample_file.file_name,
                    sample_file.info,
                    sample_file.file_date,
                ),
            )

    def _delete_experiment_details(self, cursor, experiment_id: str) -> None:
        for table in (
            TABLE_SEQUENCING_SAMPLES,
            TABLE_SEQUENCING_SAMPLE_FILES,
            TABLE_SEQUENCING_PREPARATIONS,
            TABLE_SEQUENCING_STRATEGIES,
        ):
            cursor.execute(
                f"DELETE FROM {table} WHERE experiment_id = %s",
                (experiment_id,),
            )

    def _load_sequencing_experiment(
        self, cursor, experiment_id: str
    ) -> SequencingExperiment | None:
        cursor.execute(
            f"SELECT * FROM {TABLE_SEQUENCING_EXPERIMENTS} WHERE {ID} = %s",
            (experiment_id,),
        )
        general_row = cursor.fetchone()
        if general_row is None:
            return None

        cursor.execute(
            f"SELECT * FROM {TABLE_SEQUENCING_PREPARATIONS} WHERE experiment_id = %s",
            (experiment_id,),
        )
        preparation_row = cursor.fetchone()
        if preparation_row is None:
            raise RuntimeError(
                f"Sequencing experiment {experiment_id!r} has no preparation record"
            )

        cursor.execute(
            f"SELECT * FROM {TABLE_SEQUENCING_STRATEGIES} WHERE experiment_id = %s",
            (experiment_id,),
        )
        strategy_row = cursor.fetchone()
        if strategy_row is None:
            raise RuntimeError(
                f"Sequencing experiment {experiment_id!r} has no strategy record"
            )

        cursor.execute(
            f"""
            SELECT * FROM {TABLE_SEQUENCING_SAMPLES}
            WHERE experiment_id = %s ORDER BY sample_row_id
            """,
            (experiment_id,),
        )
        sample_rows = cursor.fetchall()
        samples = []
        for row in sample_rows:
            aliquot = (
                self._load_aliquot(cursor, row["aliquot_id"])
                if row["aliquot_id"] is not None
                else None
            )
            samples.append(
                SampleInformation(
                    number=row["number"],
                    sample_id=row["sample_id"],
                    run_id=row["run_id"],
                    host_species=row["host_species"],
                    virus_species=row["virus_species"],
                    virus_strain=row["virus_strain"],
                    treatment_genotype=row["treatment_genotype"],
                    host_tissue_cell_type=row["host_tissue_cell_type"],
                    moi=row["moi"],
                    age_timepoint_value=row["age_timepoint_value"],
                    age_timepoint_unit=row["age_timepoint_unit"],
                    material_type=row["material_type"],
                    concentration_ng_per_ul=row["concentration_ng_per_ul"],
                    total_volume_ul=row["total_volume_ul"],
                    ratio_260_280=row["ratio_260_280"],
                    ratio_260_230=row["ratio_260_230"],
                    aliquot=aliquot,
                    notes=row["notes"],
                )
            )

        cursor.execute(
            f"""
            SELECT * FROM {TABLE_SEQUENCING_SAMPLE_FILES}
            WHERE experiment_id = %s ORDER BY file_hash
            """,
            (experiment_id,),
        )
        sample_files = [
            SampleFile(
                hash=row["file_hash"],
                file_name=row["file_name"],
                info=row["info"],
                file_date=row["file_date"],
            )
            for row in cursor.fetchall()
        ]

        return SequencingExperiment(
            general=GeneralInformation(
                id=general_row[ID],
                title=general_row["title"],
                description=general_row[DESCRIPTION],
                responsible_person=general_row["responsible_person"],
                date=general_row[DATE],
            ),
            preparation=SamplePreparation(
                extraction_method=preparation_row["extraction_method"],
                library_preparation=preparation_row["library_preparation"],
            ),
            samples=samples,
            sample_files=sample_files,
            strategy=SequencingStrategy(
                sequencer=strategy_row["sequencer"],
                notes=strategy_row["notes"],
                r1=strategy_row["r1"],
                r2=strategy_row["r2"],
                i1=strategy_row["i1"],
                i2=strategy_row["i2"],
            ),
        )

    def _load_aliquot(self, cursor, aliquot_id: str) -> Aliquot:
        cursor.execute(
            f"""
            SELECT
                a.{ID} AS aliquot_id,
                a.creation_time AS aliquot_creation_time,
                b.{ID} AS batch_id,
                b.{VIRUS} AS batch_virus,
                b.creation_time AS batch_creation_time,
                b.responsible_person AS batch_responsible_person
            FROM {TABLE_ALIQUOTS} AS a
            JOIN {TABLE_BATCHES} AS b ON a.batch_id = b.{ID}
            WHERE a.{ID} = %s
            """,
            (aliquot_id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise LookupError(f"Aliquot {aliquot_id!r} does not exist")

        responsible_person = self.get_user(row["batch_responsible_person"])
        if responsible_person is None:
            raise LookupError(
                f"Responsible user {row['batch_responsible_person']!r} "
                f"for aliquot {aliquot_id!r} does not exist"
            )

        return Aliquot(
            id=row["aliquot_id"],
            creation_time=row["aliquot_creation_time"],
            batch=Batch(
                id=row["batch_id"],
                virus=row["batch_virus"],
                creation_time=row["batch_creation_time"],
                responsible_person=responsible_person,
            ),
        )
