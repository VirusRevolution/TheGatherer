from socket import gaierror

import pymysql
from config.config                   import config
from database.constants              import *
from database.mariadb.project_mixin  import ProjectMixin
from database.mariadb.sequencing_mixin import SequencingMixin
from database.mariadb.session_mixin  import SessionMixin
from database.mariadb.toplevel_mixin import TopLevelMixin
from database.mariadb.user_mixin     import UserMixin
from logging                         import getLogger
from pymysql                         import ProgrammingError, OperationalError

LOG            = getLogger("MariaDB")
DB_VERSION     = "db_version"
TABLE_MISSING  = "42S02"

class MariaDB(ProjectMixin, SequencingMixin, SessionMixin, TopLevelMixin, UserMixin):
    """
    This class is an IMPLEMENTATION of the following interfaces:
    * UserDB
    """

    def __init__(self):
        """
        create connection to MariaDB, update tables if required
        """
        super().__init__()
        connection = None
        for host in config.db.hosts:
            try:
                connection = pymysql.connect(
                    host=host,
                    user=config.db.user,
                    password=config.db.password,
                    database=config.db.database,
                    port=config.db.port
                )
                LOG.info(f"Connected to database at {host}:{config.db.port}")
                break
            except Exception as oe:
                if hasattr(oe,'original_exception') and (isinstance(oe.original_exception,ConnectionRefusedError) or isinstance(oe.original_exception,gaierror)):
                    LOG.warning(oe)
        if connection is None:
            raise Exception("Failed to establish database connection!")
        self.connection = connection
        self._update_tables()

    def _create_table_aliquots(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_ALIQUOTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                {BATCH_ID},
                {CREATION_TIME} ,
                {RESPONSIBLE}
            );"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_ALIQUOTS} table created or already exists")

    def _create_table_batches(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_BATCHES} (
                {ID}            VARCHAR(64) PRIMARY KEY,
                {VIRUS}          VARCHAR(255) NOT NULL,
                {CREATION_TIME},
                {RESPONSIBLE}
            );"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_BATCHES} table created or already exists")

    def _create_table_experiments(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_EXPERIMENTS} (
                {ID} VARCHAR(64) PRIMARY KEY,
                {NAME} VARCHAR(255) NOT NULL,
                {DESCRIPTION} TEXT,
                {RESPONSIBLE},
                {DATE} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENTS} table created or already exists")

    def _create_table_experiment_aliquots(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_EXPERIMENT_ALIQUOTS} (
                {EXPERIMENT} VARCHAR(64) REFERENCES {TABLE_EXPERIMENTS}({ID}),
                {ALIQUOT} VARCHAR(64) REFERENCES {TABLE_ALIQUOTS}({ID}),
                PRIMARY KEY ({EXPERIMENT}, {ALIQUOT})
            );"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_EXPERIMENT_ALIQUOTS} table created or already exists")

    def _create_table_institutions(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_INSTITUTIONS} (
                {ID}            INT PRIMARY KEY,
                {NAME}          VARCHAR(255) NOT NULL,
                {DEPARTMENT}    VARCHAR(255),
                {CREATION_TIME}
            );"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_INSTITUTIONS} table created or already exists")


    def _create_table_settings(self):
        """
        The settings table is a key value store.
        Within this class we use it to keep track of the database version.
        :return:
        """
        sql = f"CREATE TABLE IF NOT EXISTS {TABLE_SETTINGS} (`key` VARCHAR(255) NOT NULL PRIMARY KEY, value TEXT)"
        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_SETTINGS} table created or already exists")


    def _get_db_version(self) -> int:
        """
        Read last db version from settings table.
        If the table does not exist, return 0
        :return:
        """
        try:
            with self.connection.cursor() as cursor:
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

        self._write_db_version(db_version)


    def _write_db_version(self, version: int) -> None:
        """
        write the latest db version back to the database
        :param version:
        :return:
        """
        with self.connection.cursor() as cursor:
            cursor.execute(f"INSERT INTO {TABLE_SETTINGS} (`key`, value) VALUES (%s, %s) ON DUPLICATE KEY UPDATE value = VALUES(value)", (DB_VERSION, str(version)))
            self.connection.commit()
            LOG.debug(f"Database version set to {version}")

# start of public methods

