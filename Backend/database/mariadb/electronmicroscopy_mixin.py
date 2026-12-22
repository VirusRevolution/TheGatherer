import json
from logging import getLogger

from database.constants import *
from database.electronmicroscopy_api import ElectronMicroscopyDB
from model.base import ExperimentId, File, SampleId, UserId
from model.electronmicroscopy import ImagingModalities, Sample, SamplePreparation
from pymysql.cursors import DictCursor


LOG = getLogger("MariaDB/ElectronMicroscopy")


class ElectronMicroscopyMixin(ElectronMicroscopyDB):
    def _create_electron_microscopy_tables(self) -> None:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} (
                    {EXPERIMENT_REF},
                    {SAMPLE_PREPARATION_DETAILS} TEXT NOT NULL,
                    {SAMPLE_PREP_ADDITIONAL_DETAILS} TEXT,
                    {NOTES} TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID})
                )""")
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} (
                    {EXPERIMENT_REF},
                    {INSTRUMENT} VARCHAR(255) NOT NULL,
                    {IMAGING_MODALITY_NOTES} TEXT NOT NULL,
                    {SAMPLE_QUALITY_REMARKS} TEXT,
                    {NOTES} TEXT,
                    PRIMARY KEY ({EXPERIMENT_ID})
                )""")
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_ELECTRON_MICROSCOPY_SAMPLES} (
                    {ID} VARCHAR(255) PRIMARY KEY,
                    {EXPERIMENT_REF},
                    {SAMPLE_PROVIDER_NAME} VARCHAR(255),
                    {SAMPLE_PROVIDER_EMAIL} VARCHAR(255),
                    {SAMPLE_PROVIDER_PROJECT} VARCHAR(3),
                    {NOTES} TEXT
                )""")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {TABLE_ELECTRON_MICROSCOPY_SAMPLE_FILES} ({SAMPLE_REF_EM}, {FILE_REF}, PRIMARY KEY ({SAMPLE}, {FILE}))")
        connection.commit()
        LOG.debug("Electron microscopy tables created or already exist")

    @staticmethod
    def _imaging_from_row(row: dict) -> ImagingModalities:
        data = dict(row)
        raw_notes = data.get(IMAGING_MODALITY_NOTES)
        data[IMAGING_MODALITY_NOTES] = json.loads(raw_notes) if raw_notes else []
        return ImagingModalities.model_validate(data)

    @staticmethod
    def _preparation_from_row(row: dict) -> SamplePreparation:
        data = dict(row)
        raw_details = data.get(SAMPLE_PREPARATION_DETAILS)
        data[SAMPLE_PREPARATION_DETAILS] = json.loads(raw_details) if raw_details else []
        return SamplePreparation.model_validate(data)

    def _insert_em_imaging_modalities(self, cursor, imaging: ImagingModalities) -> None:
        data = imaging.model_dump()
        data[INSTRUMENT] = imaging.instrument.value
        data[IMAGING_MODALITY_NOTES] = json.dumps([item.value for item in imaging.imaging_modality_notes])
        columns = ", ".join(data)
        marks = ", ".join(f"%({column})s" for column in data)
        query = f"INSERT INTO {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} ({columns}) VALUES ({marks})"
        cursor.execute(query, data)

    def _insert_em_sample_preparation(self, cursor, preparation: SamplePreparation) -> None:
        data = preparation.model_dump()
        data[SAMPLE_PREPARATION_DETAILS] = json.dumps([item.value for item in preparation.sample_preparation_details])
        columns = ", ".join(data)
        marks = ", ".join(f"%({column})s" for column in data)
        query = f"INSERT INTO {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} ({columns}) VALUES ({marks})"
        cursor.execute(query, data)

    def _require_experiment_for_update(self, cursor, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        query = f"SELECT 1 FROM {TABLE_EXPERIMENTS} WHERE {ID} = %s"
        params = (experiment_id,)
        if responsible_person is not None:
            query += f" AND {RESPONSIBLE} = %s"
            params += (responsible_person,)
        cursor.execute(query + " FOR UPDATE", params)
        if cursor.fetchone() is None:
            raise LookupError(experiment_id)

    def add_em_sample(self, experiment_id: ExperimentId, sample: Sample) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._require_experiment_for_update(cursor, experiment_id)
                data = sample.model_dump()
                data.pop("files")
                if sample.sample_provider_project is not None:
                    data[SAMPLE_PROVIDER_PROJECT] = sample.sample_provider_project.value
                columns = ", ".join(data)
                marks = ", ".join(f"%({column})s" for column in data)
                query = f"INSERT INTO {TABLE_ELECTRON_MICROSCOPY_SAMPLES} ({columns}) VALUES ({marks})"
                cursor.execute(query, data)
            connection.commit()
            return sample
        except Exception:
            connection.rollback()
            raise

    def add_em_sample_file(self, sample: Sample, file: File) -> Sample:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                query = f"INSERT IGNORE INTO {TABLE_ELECTRON_MICROSCOPY_SAMPLE_FILES} ({SAMPLE}, {FILE}) VALUES (%s, %s)"
                cursor.execute(query, (sample.id, file.id))
            connection.commit()
            if file.id not in sample.files:
                sample.files.append(file.id)
            return sample
        except Exception:
            connection.rollback()
            raise

    def create_em_imaging_modalities(self, imaging: ImagingModalities) -> ImagingModalities:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._insert_em_imaging_modalities(cursor, imaging)
            connection.commit()
            return imaging
        except Exception:
            connection.rollback()
            raise

    def create_em_sample_preparation(self, preparation: SamplePreparation) -> SamplePreparation:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._insert_em_sample_preparation(cursor, preparation)
            connection.commit()
            return preparation
        except Exception:
            connection.rollback()
            raise

    def delete_em_experiment(self, experiment_id: ExperimentId, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                self._require_experiment_for_update(cursor, experiment_id, responsible_person)

                cursor.execute(f"SELECT 1 FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (experiment_id,))
                has_prep = cursor.fetchone() is not None
                cursor.execute(f"SELECT 1 FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (experiment_id,))
                has_imaging = cursor.fetchone() is not None
                cursor.execute(f"SELECT 1 FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLES} WHERE {EXPERIMENT_ID} = %s LIMIT 1 FOR UPDATE", (experiment_id,))
                has_samples = cursor.fetchone() is not None

                if not (has_prep or has_imaging or has_samples):
                    raise LookupError(experiment_id)

                cursor.execute(
                    f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLE_FILES} WHERE {SAMPLE} IN (SELECT {ID} FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLES} WHERE {EXPERIMENT_ID} = %s)",
                    (experiment_id,),
                )
                cursor.execute(f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
                cursor.execute(f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
                cursor.execute(f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def get_em_imaging_modalities(self, experiment_id: ExperimentId) -> ImagingModalities | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._imaging_from_row(row)

    def get_em_sample(self, sample_id: SampleId, experiment_id: ExperimentId) -> Sample | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLES} WHERE {ID} = %s AND {EXPERIMENT_ID} = %s", (sample_id, experiment_id))
            row = cursor.fetchone()
            if row is None:
                return None
            sample = Sample.model_validate(row)
            cursor.execute(f"SELECT {FILE} FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLE_FILES} WHERE {SAMPLE} = %s", (sample_id,))
            for file_row in cursor.fetchall():
                sample.files.append(file_row[FILE])
            return sample

    def get_em_sample_preparation(self, experiment_id: ExperimentId) -> SamplePreparation | None:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s", (experiment_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._preparation_from_row(row)

    def get_em_samples(self, experiment_id: ExperimentId) -> list[Sample]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLES} WHERE {EXPERIMENT_ID} = %s ORDER BY {ID}", (experiment_id,))
            samples = [Sample.model_validate(row) for row in cursor.fetchall()]
            if len(samples):
                sample_map = {sample.id: sample for sample in samples}
                marks = ", ".join(["%s"] * len(sample_map))
                cursor.execute(f"SELECT {SAMPLE}, {FILE} FROM {TABLE_ELECTRON_MICROSCOPY_SAMPLE_FILES} WHERE {SAMPLE} IN ({marks})", tuple(sample_map))
                for row in cursor.fetchall():
                    sample_map[row[SAMPLE]].files.append(row[FILE])
            return samples

    def list_em_imaging_modalities(self, responsible_person: UserId | None = None) -> list[ImagingModalities]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"SELECT imaging.* FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} imaging JOIN {TABLE_EXPERIMENTS} experiment ON experiment.{ID} = imaging.{EXPERIMENT_ID}"
            params = ()
            if responsible_person is not None:
                query += f" WHERE experiment.{RESPONSIBLE} = %s"
                params = (responsible_person,)
            cursor.execute(query + f" ORDER BY imaging.{EXPERIMENT_ID}", params)
            return [self._imaging_from_row(row) for row in cursor.fetchall()]

    def list_em_sample_preparations(self, responsible_person: UserId | None = None) -> list[SamplePreparation]:
        with self.connection().cursor(cursor=DictCursor) as cursor:
            query = f"SELECT prep.* FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} prep JOIN {TABLE_EXPERIMENTS} experiment ON experiment.{ID} = prep.{EXPERIMENT_ID}"
            params = ()
            if responsible_person is not None:
                query += f" WHERE experiment.{RESPONSIBLE} = %s"
                params = (responsible_person,)
            cursor.execute(query + f" ORDER BY prep.{EXPERIMENT_ID}", params)
            return [self._preparation_from_row(row) for row in cursor.fetchall()]

    def update_em_imaging_modalities(self, imaging: ImagingModalities, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._require_experiment_for_update(cursor, imaging.experiment_id, responsible_person)
                cursor.execute(f"SELECT 1 FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (imaging.experiment_id,))
                if cursor.fetchone() is None:
                    raise LookupError(imaging.experiment_id)
                cursor.execute(f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_IMAGING_MODALITIES} WHERE {EXPERIMENT_ID} = %s", (imaging.experiment_id,))
                self._insert_em_imaging_modalities(cursor, imaging)
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def update_em_sample_preparation(self, preparation: SamplePreparation, responsible_person: UserId | None = None) -> None:
        connection = self.connection()
        try:
            with connection.cursor(cursor=DictCursor) as cursor:
                self._require_experiment_for_update(cursor, preparation.experiment_id, responsible_person)
                cursor.execute(f"SELECT 1 FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s FOR UPDATE", (preparation.experiment_id,))
                if cursor.fetchone() is None:
                    raise LookupError(preparation.experiment_id)
                cursor.execute(f"DELETE FROM {TABLE_ELECTRON_MICROSCOPY_PREPARATIONS} WHERE {EXPERIMENT_ID} = %s", (preparation.experiment_id,))
                self._insert_em_sample_preparation(cursor, preparation)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
