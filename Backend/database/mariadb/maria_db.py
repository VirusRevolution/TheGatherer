import json
import pymysql, threading
from config.config                     import config
from database.constants                import *
from database.mariadb.file_mixin       import FileMixin
from database.mariadb.infection_mixin  import InfectionExperimentMixin
from database.mariadb.nanoparticle_mixin import NanoparticleMixin
from database.mariadb.project_mixin    import ProjectMixin
from database.mariadb.sequencing_mixin import SequencingMixin
from database.mariadb.session_mixin    import SessionMixin
from database.mariadb.toplevel_mixin   import TopLevelMixin
from database.mariadb.user_mixin       import UserMixin
from logging                           import getLogger
from pymysql                           import ProgrammingError
from socket                            import gaierror

LOG            = getLogger("MariaDB")
DB_VERSION     = "db_version"
TABLE_MISSING  = "42S02"

class MariaDB(FileMixin, InfectionExperimentMixin, NanoparticleMixin, ProjectMixin, SequencingMixin, SessionMixin, TopLevelMixin, UserMixin):
    """
    This class is an IMPLEMENTATION of the following interfaces:
    * UserDB
    """

    def __init__(self):
        """
        create connection to MariaDB, update tables if required
        """
        super().__init__()
        self._conn_params = dict(
            user=config.db.user,
            password=config.db.password,
            database=config.db.database,
            port=config.db.port,
        )
        connection = None
        for host in config.db.hosts:
            try:
                self._conn_params['host'] = host
                connection = pymysql.connect(**self._conn_params)
                LOG.info(f"Connected to database at {host}:{config.db.port}")
                break
            except Exception as oe:
                if hasattr(oe,'original_exception') and (isinstance(oe.original_exception,ConnectionRefusedError) or isinstance(oe.original_exception,gaierror)):
                    LOG.warning(oe)
        if connection is None:
            raise Exception("Failed to establish database connection!")
        self._local = threading.local()
        self._update_tables()

    def _create_table_institutions(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INSTITUTIONS} (
                {ID}            INT PRIMARY KEY,
                {NAME}          VARCHAR(255) NOT NULL,
                {DEPARTMENT}    VARCHAR(255),
                {CREATION_TIME_COLUMN}
            );"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_INSTITUTIONS} table created or already exists")


    def _create_table_settings(self):
        """
        The settings table is a key value store.
        Within this class we use it to keep track of the database version.
        :return:
        """
        sql = f"CREATE TABLE IF NOT EXISTS {TABLE_SETTINGS} (`key` VARCHAR(255) NOT NULL PRIMARY KEY, value TEXT)"
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_SETTINGS} table created or already exists")


    def _get_db_version(self) -> int:
        """
        Read last db version from settings table.
        If the table does not exist, return 0
        :return:
        """
        try:
            connection = self.connection()
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT value FROM {TABLE_SETTINGS} WHERE `key` = '{DB_VERSION}'")
                result = cursor.fetchone()
                if result is None:
                    return 0
        except ProgrammingError as e:
            return 0 # TODO: only catch table missing error, raise all other ones

        return int(result[0])


    def _update0(self) -> int:
        """
        this method is used to create the settings table
        :return: new value for db_version
        """
        self._create_table_settings()
        return 1


    def _update1(self) -> int:
        """
        this method is used to create the settings table
        :return: new value for db_version
        """
        self._create_table_institutions()
        self._create_table_users()
        return 2


    def _update2(self) -> int:
        """
        this method is used to create the sessions table
        :return: new value for db_version
        """
        self._create_table_sessions()
        return 3


    def _update3(self) -> int:
        """
        this method is used to create the tables for the top-level structure
        :return: new value db_version
        """
        self._create_table_batches()
        self._create_table_aliquots()
        self._create_table_experiments()
        self._create_table_experiment_aliquots()
        self._create_table_files()
        return 4

    def _update4(self) -> int:
        """
        this method is used to create the tables for the top-level structure
        :return: new value db_version
        """
        self._create_table_project_paths()
        return 5

    def _update5(self) -> int:
        """
        create the tables for sequencing experiments
        :return: new value for db_version
        """
        self._create_sequencing_tables()
        return 6

    def _update6(self) -> int:
        self._create_infection_tables()
        return 7

    def _update7(self) -> int:
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"SHOW COLUMNS FROM {TABLE_FILES}")
            columns = {row[0] for row in cursor.fetchall()}
            if "file_size" not in columns:
                cursor.execute(f"ALTER TABLE {TABLE_FILES} ADD COLUMN file_size BIGINT")
            if "notes" not in columns:
                cursor.execute(f"ALTER TABLE {TABLE_FILES} ADD COLUMN notes TEXT")
            connection.commit()
        self._create_nanoparticle_tables()
        return 8

    def _update8(self) -> int:
        connection = self.connection()
        legacy_sample_files_table = "nanoparticle_sample_files"
        with connection.cursor() as cursor:
            cursor.execute(f"SHOW COLUMNS FROM {TABLE_NANOPARTICLE_SAMPLES}")
            columns = {row[0] for row in cursor.fetchall()}
            if "files" not in columns:
                cursor.execute(
                    f"ALTER TABLE {TABLE_NANOPARTICLE_SAMPLES} ADD COLUMN files LONGTEXT NULL"
                )
                cursor.execute(
                    f"UPDATE {TABLE_NANOPARTICLE_SAMPLES} SET files = '[]' WHERE files IS NULL"
                )
                cursor.execute(
                    f"ALTER TABLE {TABLE_NANOPARTICLE_SAMPLES} MODIFY files LONGTEXT NOT NULL"
                )

            cursor.execute("SHOW TABLES LIKE %s", (legacy_sample_files_table,))
            if cursor.fetchone() is not None:
                cursor.execute(
                    f"SELECT {SAMPLE}, {FILE} FROM {legacy_sample_files_table} "
                    f"ORDER BY {SAMPLE}, {FILE}"
                )
                files_by_sample = {}
                for sample_id, file_id in cursor.fetchall():
                    files_by_sample.setdefault(sample_id, []).append(file_id)
                for sample_id, file_ids in files_by_sample.items():
                    cursor.execute(
                        f"UPDATE {TABLE_NANOPARTICLE_SAMPLES} SET files = %s WHERE {ID} = %s",
                        (json.dumps(file_ids), sample_id),
                    )
                cursor.execute(f"DROP TABLE {legacy_sample_files_table}")
            connection.commit()
        self._create_nanoparticle_tables()
        return 9

    def _update_tables(self):
        """
        create/update tables as required
        :return:
        """
        db_version = self._get_db_version()
        if db_version == 0:
            db_version = self._update0()
        if db_version == 1:
            db_version = self._update1()
        if db_version == 2:
            db_version = self._update2()
        if db_version == 3:
            db_version = self._update3()
        if db_version == 4:
            db_version = self._update4()
        if db_version == 5:
            db_version = self._update5()
        if db_version == 6:
            db_version = self._update6()
        if db_version == 7:
            db_version = self._update7()
        if db_version == 8:
            db_version = self._update8()

        # create/update tables here

        self._write_db_version(db_version)


    def _write_db_version(self, version: int) -> None:
        """
        write the latest db version back to the database
        :param version:
        :return:
        """
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"INSERT INTO {TABLE_SETTINGS} (`key`, value) VALUES (%s, %s) ON DUPLICATE KEY UPDATE value = VALUES(value)", (DB_VERSION, str(version)))
            connection.commit()
            LOG.debug(f"Database version set to {version}")

# start of public methods

    def connection(self) -> pymysql.Connection:
        conn = getattr(self._local, "connection", None)
        if conn is None or not conn.open:
            conn = pymysql.connect(**self._conn_params)
            self._local.connection = conn
        return conn
