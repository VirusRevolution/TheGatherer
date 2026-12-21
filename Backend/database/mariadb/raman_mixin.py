import traceback

from database.constants import *
from database.raman_api import RamanDB
from logging            import getLogger
from model.base         import ExperimentId, SampleId, File
from model.raman        import ExperimentSetup, RamanExperiment, Sample, SamplePreparation
from pymysql.cursors    import DictCursor

LOG = getLogger("MariaDB/Raman")


class RamanMixin(RamanDB):

    def _create_raman_tables(self) -> None:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"""CREATE TABLE IF NOT EXISTS {TABLE_RAMAN_PREPARATIONS} (
                    {EXPERIMENT_REF},
                    {ANTIBIOTICS} TEXT,
                    {ANTIBIOTICS_ABBREVIATION} TEXT,
                    {INCUBATION_DURATION_MIN} INT,
                    {CONCENTRATION_MG_PER_L} DOUBLE,
                    {GROWTH_EXPECTED} BOOLEAN,
                    {EXPERIMENTATOR} TEXT,
                    {RAMAN_OPERATOR} TEXT,
                    {NOTES} TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID}))""")
            cursor.execute(f"""CREATE TABLE IF NOT EXISTS {TABLE_RAMAN_SETUPS} (
                    {EXPERIMENT_REF},
                    {STANDARD} BOOLEAN,
                    {STANDARD_INTENSITY} BOOLEAN,
                    {DARK_BACKGROUND} BOOLEAN,
                    {REFERENCE_SAMPLE} BOOLEAN,
                    {INTERFERENT_SAMPLE} BOOLEAN,
                    {INCLUDE} BOOLEAN,
                    {OBJECTIVE} TEXT,
                    {MEASUREMENT_MODE} TEXT,
                    {LASER_WAVELENGTH_NM} INT,
                    {SPECTRAL_CENTER_CM_INVERSE} DOUBLE,
                    {GRATING_LINES_PER_MM} INT,
                    {WAVENUMBER_REGION_MIN_CM_INVERSE} INT,
                    {WAVENUMBER_REGION_MAX_CM_INVERSE} INT,
                    {LASER_POWER_MW} INT,
                    {INTEGRATION_TIME_S} DOUBLE,
                    {SUBTRACT_ME} BOOLEAN,
                    {THEORETICAL_SPECTRA_COUNT} INT,
                    {MEDIUM} TEXT,
                    {NOTES} TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID}))""")
            cursor.execute(f"""CREATE TABLE IF NOT EXISTS {TABLE_RAMAN_SAMPLES} (
                    {ID} VARCHAR(255) PRIMARY KEY,
                    {EXPERIMENT_REF},
                    {NOTES} TEXT)""")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_RAMAN_SAMPLE_FILES} ({SAMPLE_REF_RAMAN}, {FILE_REF}, PRIMARY KEY ({SAMPLE}, {FILE}))")
        connection.commit()
        LOG.debug("Raman tables created or already exist")


    def create_raman_experiment(self, experiment: RamanExperiment) -> RamanExperiment:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                self._insert_raman_experiment_details(cursor, experiment)
            connection.commit()
        except Exception:
            LOG.error("Failed to insert Raman experiment:")
            connection.rollback()
            traceback.print_exc()
            raise
        return experiment.model_copy(update={"samples": []})

    def add_raman_sample(self, sample: Sample) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT 1 FROM {TABLE_RAMAN_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (sample.experiment,))
                if cursor.fetchone() is None:
                    raise LookupError(sample.experiment)
                cursor.execute(
                    f"INSERT INTO {TABLE_RAMAN_SAMPLES} ({ID}, {EXPERIMENT_ID}, {NOTES}) VALUES (%s, %s, %s)",
                    (sample.id, sample.experiment, sample.notes),
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return sample.model_copy(update={"files": []})

    def get_raman_samples(self, experiment: ExperimentId, sample_id: SampleId | None = None) -> list[Sample]:
        connection = self.connection()
        samples    = []
        with connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_RAMAN_SAMPLES} WHERE {EXPERIMENT_ID} = %s"
            args  = (experiment,)
            if sample_id is not None:
                query += f" AND {ID} = %s"
                args  += (sample_id,)
            cursor.execute(query + f" ORDER BY {ID}", args)
            for row in cursor.fetchall():
                samples.append(Sample(id=row[ID], experiment=experiment, notes=row[NOTES], files=[]))

            if samples:
                sample_map = {sample.id: sample for sample in samples}
                marks      = ", ".join(["%s"] * len(sample_map))
                cursor.execute(f"SELECT {SAMPLE}, {FILE} FROM {TABLE_RAMAN_SAMPLE_FILES} WHERE {SAMPLE} IN ({marks})", tuple(sample_map))
                for row in cursor.fetchall():
                    sample_map[row[SAMPLE]].files.append(row[FILE])
        return samples

    def add_raman_sample_file(self, sample: Sample, file: File) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"INSERT IGNORE INTO {TABLE_RAMAN_SAMPLE_FILES} ({SAMPLE}, {FILE}) VALUES (%s, %s)"
                cursor.execute(query, (sample.id, file.id))
                connection.commit()
                if file.id not in sample.files:
                    sample.files.append(file.id)
                return sample
        except Exception:
            connection.rollback()
            raise

    def get_raman_experiment(self, experiment: ExperimentId) -> RamanExperiment | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            return self._load_raman_experiment(cursor, experiment)

    def _insert_raman_experiment_details(self, cursor, experiment: RamanExperiment) -> None:
        preparation = experiment.preparation
        setup       = experiment.setup

        cursor.execute(
            f"""
            INSERT INTO {TABLE_RAMAN_PREPARATIONS} (
                {EXPERIMENT_ID}, {ANTIBIOTICS}, {ANTIBIOTICS_ABBREVIATION}, {INCUBATION_DURATION_MIN},
                {CONCENTRATION_MG_PER_L}, {GROWTH_EXPECTED}, {EXPERIMENTATOR}, {RAMAN_OPERATOR}, {NOTES}
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                experiment.experiment,
                preparation.antibiotic,
                preparation.antibiotic_abbreviation,
                preparation.incubation_duration_min,
                preparation.concentration_mg_per_l,
                preparation.growth_expected,
                preparation.experimentator,
                preparation.raman_operator,
                preparation.notes,
            ),
        )
        cursor.execute(
            f"""
            INSERT INTO {TABLE_RAMAN_SETUPS} (
                {EXPERIMENT_ID}, {STANDARD}, {STANDARD_INTENSITY}, {DARK_BACKGROUND}, {REFERENCE_SAMPLE},
                {INTERFERENT_SAMPLE}, {INCLUDE}, {OBJECTIVE}, {MEASUREMENT_MODE}, {LASER_WAVELENGTH_NM},
                {SPECTRAL_CENTER_CM_INVERSE}, {GRATING_LINES_PER_MM}, {WAVENUMBER_REGION_MIN_CM_INVERSE},
                {WAVENUMBER_REGION_MAX_CM_INVERSE}, {LASER_POWER_MW}, {INTEGRATION_TIME_S}, {SUBTRACT_ME},
                {THEORETICAL_SPECTRA_COUNT}, {MEDIUM}, {NOTES}
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                experiment.experiment,
                setup.standard,
                setup.standard_intensity,
                setup.dark_background,
                setup.reference_sample,
                setup.interferent_sample,
                setup.include,
                setup.objective,
                setup.measurement_mode,
                setup.laser_wavelength_nm,
                setup.spectral_center_cm_inverse,
                setup.grating_lines_per_mm,
                setup.wavenumber_region_min_cm_inverse,
                setup.wavenumber_region_max_cm_inverse,
                setup.laser_power_mw,
                setup.integration_time_s,
                setup.subtract_me,
                setup.theoretical_spectra_count,
                setup.medium,
                setup.notes,
            ),
        )

    def _load_raman_experiment(self, cursor, experiment_id: ExperimentId) -> RamanExperiment | None:
        cursor.execute(f"SELECT * FROM {TABLE_RAMAN_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
        preparation_row = cursor.fetchone()
        if preparation_row is None:
            return None

        cursor.execute(f"SELECT * FROM {TABLE_RAMAN_SETUPS} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
        setup_row = cursor.fetchone()
        if setup_row is None:
            raise RuntimeError(f"Raman experiment {experiment_id!r} has no setup record")

        cursor.execute(f"SELECT {ID} FROM {TABLE_RAMAN_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID}", (experiment_id,))
        samples = [row[ID] for row in cursor.fetchall()]

        return RamanExperiment(
            experiment=experiment_id,
            preparation=SamplePreparation.model_validate(dict(preparation_row, antibiotic=preparation_row[ANTIBIOTICS])),
            setup=ExperimentSetup.model_validate(setup_row),
            samples=samples,
        )