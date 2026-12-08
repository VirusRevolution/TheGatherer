from logging import getLogger
from database.constants    import *
from database.infection_api import InfectionExperimentDB

LOG = getLogger("MariaDB/Infection")

class InfectionExperimentMixin(InfectionExperimentDB):

    def _create_infection_tables(self):
        self._create_infection_sample_info_table()
        self._create_infection_sample_files_table()
        self._create_infection_sample_information_table()
        self._create_infection_general_info_table()
        self._create_infection_file_links_table()

    def _create_infection_sample_info_table(self):
        with self.connection.cursor() as cursor:
            sql = f"""
                            CREATE TABLE IF NOT EXISTS {TABLE_INFECTION_BATCHES} (
                                {BATCH_NUMBER} VARCHAR(255) PRIMARY KEY,
                                {BATCH_ID},
                                {BATCH_PREP_DATE} DATETIME,
                                {CELL_CULTURE_PASSAGE} VARCHAR(255),
                                {MATERIAL_TYPE} VARCHAR(255),
                                {MATERIAL_VOLUME} INT, # mililiter
                                {PHYSICAL_STATE} VARCHAR(255),
                                {RECONSTITUTION_METHOD} TEXT,
                                {CULTURE_MEDIUM} VARHCHAR(255),
                                {ANTIBIOTICS} TEXT,
                                {TITER} DOUBLE, 
                                {STORAGE_SPEC} TEXT,
                                {CONTAMINATION} TEXT,
                                {TREATMENT} TEXTT,
                                {IDENTITY_METHODS} TEXT,
                                {NOTES} TEXT
                            )"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_USERS} table created or already exists")