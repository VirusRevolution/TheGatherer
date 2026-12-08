TABLE_ALIQUOTS      = "aliquots"
TABLE_BATCHES       = "batches"
TABLE_EXPERIMENTS   = "experiments"
TABLE_EXPERIMENT_ALIQUOTS = "experiments_aliquots"
TABLE_INSTITUTIONS  = "institutions"
TABLE_PROJECT_PERMISSIONS = "project_permissions"
TABLE_SETTINGS      = "settings"
TABLE_SESSIONS      = "sessions"
TABLE_USERS         = "users"

ALIQUOT = "aliquot"
ID          = "id"
EXPERIMENT = "experiment"
USER_ID = "email"
BATCH_ID = "batch_id"
BATCH_ID_COLUMN = f"{BATCH_ID} VARCHAR(64) REFERENCES {TABLE_BATCHES}({ID})"

CREATION_TIME = "creation_time"
CREATION_TIME_COLUMN = f"{CREATION_TIME} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"

DATE        = "date"
DEPARTMENT  = "department"
DESCRIPTION = "description"
EXPIRATION = "expiration"

INSTITUTION = "institution"

NAME = "name"
PERMISSION = "permission"
PROJECT = "project"
RESPONSIBLE = "responsible_person"
RESPONSIBLE_COLUMN = f"{RESPONSIBLE} VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({USER_ID})"
SESSION_ID = "session_id"
VIRUS = "virus"

def not_implemented():
    raise RuntimeError("This method must be overwritten!")
