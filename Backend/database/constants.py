TABLE_ALIQUOTS      = "aliquots"
TABLE_BATCHES       = "batches"
TABLE_EXPERIMENTS   = "experiments"
TABLE_EXPERIMENT_ALIQUOTS = "experiments_aliquots"
TABLE_INFECTION_BATCHES   = "infection_batches"
TABLE_INFECTION_EXPERIMENTS = "infection_experiments"
TABLE_INFECTION_SAMPLES   = "infection_samples"
TABLE_INFECTION_SAMPLE_FILES = "infection_sample_files"
TABLE_INSTITUTIONS        = "institutions"
TABLE_PROJECT_PERMISSIONS = "project_permissions"
TABLE_SETTINGS      = "settings"
TABLE_SESSIONS      = "sessions"
TABLE_USERS         = "users"

ALIQUOT = "aliquot"
ID          = "id"
EXPERIMENT = "experiment"
USER_ID = "user_id"
BATCH_ID = "batch_id"
BATCH_ID_COLUMN = f"{BATCH_ID} VARCHAR(64) REFERENCES {TABLE_BATCHES}({ID})"

CREATION_TIME = "creation_time"
CREATION_TIME_COLUMN = f"{CREATION_TIME} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"
ID      = "id"
USER_ID = "email"

ALIQUOT     = "aliquot"
ANTIBIOTICS = "antibiotics"

BATCH_ID        = f"batch_id VARCHAR(64) REFERENCES {TABLE_BATCHES}({ID})"
BATCH_NUMBER    = "batch_number"
BATCH_PREP_DATE = "batch_prep_date"

CELL_CULTURE_PASSAGE = "cell_culture_passage"
CONTAMINATION        = "contamination"
CULTURE_MEDIUM       = "culture_medium"
CREATION_TIME        = "creation_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"

DATE        = "date"
DEPARTMENT  = "department"
DESCRIPTION = "description"

IDENTITY_METHODS = "identity_methods"

EXPERIMENT = "experiment"
EXPIRATION = "expiration"

INSTITUTION = "institution"

NAME = "name"
PERMISSION = "permission"
PROJECT = "project"
RESPONSIBLE = "responsible_person"
RESPONSIBLE_COLUMN = f"{RESPONSIBLE} VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({ID})"
SESSION_ID = "session_id"
MATERIAL_TYPE   = "material_type"
MATERIAL_VOLUME = "material_volume"

NAME  = "name"
NOTES = "notes"

PERMISSION     = "permission"
PHYSICAL_STATE = "physical_state"
PROJECT        = "project"

RECONSTITUTION_METHOD = "reconstitution_method"
RESPONSIBLE           = f"responsible_person VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({USER_ID})"
SESSION_ID            = "session_id"
STORAGE_SPEC          = "storage_spec"

TITER     = "titer"
TREATMENT = "treatment"


VIRUS = "virus"

def not_implemented():
    raise RuntimeError("This method must be overwritten!")