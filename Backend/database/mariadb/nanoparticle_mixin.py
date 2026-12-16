import json
import traceback

from database.constants import *
from database.nanoparticle_api import NanoparticleDB
from logging import getLogger
from model.base import BatchId, ExperimentId, File, UserId
from model.nanoparticle import (
    NanoparticleBatchDetails,
    NanoparticleExperimentSetup,
    NanoparticleSample,
)
from pymysql.cursors import DictCursor


LOG = getLogger("MariaDB/Nanoparticle")


class NanoparticleMixin(NanoparticleDB):

    def _create_nanoparticle_tables(self) -> None:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_BATCH_DETAILS} (
                    {BATCH_REF},
                    source_group VARCHAR(255),
                    PRIMARY KEY ({BATCH_ID})
                )
            """)
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} (
                    {EXPERIMENT_REF},
                    measurement_technique TEXT,
                    description TEXT,
                    laser TEXT,
                    objective_lens TEXT,
                    delivery_fiber TEXT,
                    fiber_holder TEXT,
                    polarization_controller TEXT,
                    optical_filter TEXT,
                    camera TEXT,
                    temperature_sensor TEXT,
                    stage TEXT,
                    microscope TEXT,
                    fiber_type TEXT,
                    waveguide_fabrication TEXT,
                    waveguide_characteristics TEXT,
                    notes TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID})
                )
            """)
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NANOPARTICLE_SAMPLES} (
                    {ID} BIGINT AUTO_INCREMENT PRIMARY KEY,
                    {EXPERIMENT_REF},
                    sample_name VARCHAR(255) NOT NULL,
                    sample_label VARCHAR(255),
                    project_group_number VARCHAR(3) NOT NULL,
                    contact_person VARCHAR(255) NOT NULL,
                    sample_prep_method TEXT NOT NULL,
                    stock_concentration TEXT NOT NULL,
                    observation_volume INT NOT NULL,
                    detectable_particles_per_frame INT NOT NULL,
                    dilution_factor TEXT NOT NULL,
                    final_concentration TEXT NOT NULL,
                    total_prepared_volume INT NOT NULL,
                    storage_temp INT NOT NULL,
                    diameter TEXT,
                    pl_emission TEXT,
                    surface_ligands TEXT,
                    particle_size TEXT,
                    carboxyl_content TEXT,
                    type TEXT,
                    reference_doi VARCHAR(255),
                    exposure_time_ms INT NOT NULL,
                    fps INT NOT NULL,
                    temperature_deg_c DECIMAL(10, 3) NOT NULL,
                    notes TEXT,
                    files LONGTEXT NOT NULL
                )
            """)
        connection.commit()
        LOG.debug("Nanoparticle tables created or already exist")

    def create_nanoparticle_batch(self, batch: NanoparticleBatchDetails) -> NanoparticleBatchDetails:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO {TABLE_NANOPARTICLE_BATCH_DETAILS} ({BATCH_ID}, source_group) VALUES (%s, %s)",
                    (batch.batch_id, batch.source_group),
                )
            connection.commit()
            return batch
        except Exception:
            connection.rollback()
            raise

    def get_nanoparticle_batch_details(self, batch_id: BatchId) -> NanoparticleBatchDetails | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(
                f"SELECT * FROM {TABLE_NANOPARTICLE_BATCH_DETAILS} WHERE {BATCH_ID} = %s",
                (batch_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return NanoparticleBatchDetails(batch_id=row[BATCH_ID], source_group=row["source_group"])

    def create_nanoparticle_experiment(self, experiment: NanoparticleExperimentSetup) -> NanoparticleExperimentSetup:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                self._insert_experiment_setup(cursor, experiment)
            connection.commit()
            return experiment
        except Exception:
            connection.rollback()
            traceback.print_exc()
            raise

    def _insert_experiment_setup(self, cursor, setup: NanoparticleExperimentSetup) -> None:
        data = setup.model_dump(exclude={"experiment"})
        columns = ", ".join([EXPERIMENT_ID] + list(data))
        values = ", ".join(["%s"] * (len(data) + 1))
        cursor.execute(
            f"INSERT INTO {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} ({columns}) VALUES ({values})",
            (setup.experiment,) + tuple(data.values()),
        )

    def get_nanoparticle_experiment(self, experiment_id: ExperimentId) -> NanoparticleExperimentSetup | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(
                f"SELECT * FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s",
                (experiment_id,),
            )
            setup_row = cursor.fetchone()
            if setup_row is None:
                return None
            return self._setup_from_row(experiment_id, setup_row)

    def list_nanoparticle_experiments(self, responsible_person: UserId | None = None) -> list[NanoparticleExperimentSetup]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"""
                SELECT setup.* FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} setup
                JOIN {TABLE_EXPERIMENTS} experiment ON experiment.{ID} = setup.{EXPERIMENT_ID}
            """
            params = ()
            if responsible_person is not None:
                query += f" WHERE experiment.{RESPONSIBLE} = %s"
                params = (responsible_person,)
            cursor.execute(query + f" ORDER BY setup.{EXPERIMENT_ID}", params)
            return [
                self._setup_from_row(row[EXPERIMENT_ID], row)
                for row in cursor.fetchall()
            ]

    def _setup_from_row(self, experiment_id: ExperimentId, setup_row: dict) -> NanoparticleExperimentSetup:
        return NanoparticleExperimentSetup(
            experiment=experiment_id,
            measurement_technique=setup_row["measurement_technique"],
            description=setup_row["description"],
            laser=setup_row["laser"],
            objective_lens=setup_row["objective_lens"],
            delivery_fiber=setup_row["delivery_fiber"],
            fiber_holder=setup_row["fiber_holder"],
            polarization_controller=setup_row["polarization_controller"],
            optical_filter=setup_row["optical_filter"],
            camera=setup_row["camera"],
            temperature_sensor=setup_row["temperature_sensor"],
            stage=setup_row["stage"],
            microscope=setup_row["microscope"],
            fiber_type=setup_row["fiber_type"],
            waveguide_fabrication=setup_row["waveguide_fabrication"],
            waveguide_characteristics=setup_row["waveguide_characteristics"],
            notes=setup_row["notes"],
        )

    def add_nanoparticle_sample(self, experiment_id: ExperimentId, sample: NanoparticleSample) -> NanoparticleSample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s FOR UPDATE",
                    (experiment_id,),
                )
                if cursor.fetchone() is None:
                    raise LookupError(experiment_id)

                data = sample.model_dump()
                data.pop("id")
                data["files"] = json.dumps(data["files"])
                data[EXPERIMENT_ID] = experiment_id
                data.pop("experiment_id", None)

                columns = ", ".join([EXPERIMENT_ID] + list(data))
                placeholders = ", ".join(["%s"] * (len(data) + 1))
                cursor.execute(
                    f"INSERT INTO {TABLE_NANOPARTICLE_SAMPLES} ({columns}) VALUES ({placeholders})",
                    (experiment_id,) + tuple(data.values()),
                )
                sample.id = cursor.lastrowid
            connection.commit()
            return sample
        except Exception:
            connection.rollback()
            raise

    def get_nanoparticle_samples(self, experiment_id: ExperimentId) -> list[NanoparticleSample]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(
                f"SELECT * FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID}",
                (experiment_id,),
            )
            return [self._sample_from_row(cursor, row) for row in cursor.fetchall()]

    def get_nanoparticle_sample(self, sample_id: int, experiment_id: ExperimentId) -> NanoparticleSample | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(
                f"SELECT * FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {ID} = %s AND {EXPERIMENT_ID} = %s",
                (sample_id, experiment_id),
            )
            row = cursor.fetchone()
            return None if row is None else self._sample_from_row(cursor, row)

    def _sample_from_row(self, cursor, row: dict) -> NanoparticleSample:
        files = json.loads(row["files"]) if row["files"] else []
        return NanoparticleSample(
            id=row[ID],
            experiment_id=row[EXPERIMENT_ID],
            sample_name=row["sample_name"],
            sample_label=row["sample_label"],
            project_group_number=row["project_group_number"],
            contact_person=row["contact_person"],
            sample_prep_method=row["sample_prep_method"],
            stock_concentration=row["stock_concentration"],
            observation_volume=row["observation_volume"],
            detectable_particles_per_frame=row["detectable_particles_per_frame"],
            dilution_factor=row["dilution_factor"],
            final_concentration=row["final_concentration"],
            total_prepared_volume=row["total_prepared_volume"],
            storage_temp=row["storage_temp"],
            diameter=row["diameter"],
            pl_emission=row["pl_emission"],
            surface_ligands=row["surface_ligands"],
            particle_size=row["particle_size"],
            carboxyl_content=row["carboxyl_content"],
            type=row["type"],
            reference_doi=row["reference_doi"],
            exposure_time_ms=row["exposure_time_ms"],
            fps=row["fps"],
            temperature_deg_c=float(row["temperature_deg_c"]),
            notes=row["notes"],
            files=files,
        )

    def add_nanoparticle_sample_file(self, sample: NanoparticleSample, file: File) -> NanoparticleSample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT files FROM {TABLE_NANOPARTICLE_SAMPLES} "
                    f"WHERE {ID} = %s AND {EXPERIMENT_ID} = %s FOR UPDATE",
                    (sample.id, sample.experiment_id),
                )
                row = cursor.fetchone()
                if row is None:
                    raise LookupError(sample.id)
                files = json.loads(row[0]) if row[0] else []
                if file.id in files:
                    connection.rollback()
                    sample.files = files
                    return sample

                cursor.execute(
                    f"SELECT 1 FROM {TABLE_FILES} WHERE {ID} = %s",
                    (file.id,),
                )
                if cursor.fetchone() is None:
                    raise LookupError(file.id)

                files.append(file.id)
                cursor.execute(
                    f"UPDATE {TABLE_NANOPARTICLE_SAMPLES} SET files = %s "
                    f"WHERE {ID} = %s AND {EXPERIMENT_ID} = %s",
                    (json.dumps(files), sample.id, sample.experiment_id),
                )
                connection.commit()
                sample.files = files
            return sample
        except Exception:
            connection.rollback()
            raise

    def update_nanoparticle_experiment(self, experiment: NanoparticleExperimentSetup, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"SELECT 1 FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
                params = (experiment.experiment,)
                if responsible_person is not None:
                    query += f" AND {RESPONSIBLE} = %s"
                    params += (responsible_person,)
                cursor.execute(query + " FOR UPDATE", params)
                if cursor.fetchone() is None:
                    raise LookupError(experiment.experiment)

                cursor.execute(
                    f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} "
                    f"WHERE {EXPERIMENT_ID} = %s FOR UPDATE",
                    (experiment.experiment,),
                )
                if cursor.fetchone() is None:
                    raise LookupError(experiment.experiment)

                cursor.execute(
                    f"DELETE FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s",
                    (experiment.experiment,),
                )
                self._insert_experiment_setup(cursor, experiment)
            connection.commit()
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

                cursor.execute(
                    f"SELECT 1 FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} "
                    f"WHERE {EXPERIMENT_ID} = %s FOR UPDATE",
                    (experiment_id,),
                )
                if cursor.fetchone() is None:
                    raise LookupError(experiment_id)

                cursor.execute(
                    f"DELETE FROM {TABLE_NANOPARTICLE_SAMPLES} WHERE {EXPERIMENT_ID} = %s",
                    (experiment_id,),
                )
                cursor.execute(
                    f"DELETE FROM {TABLE_NANOPARTICLE_EXPERIMENT_SETUP} WHERE {EXPERIMENT_ID} = %s",
                    (experiment_id,),
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
