TABLE_ALIQUOTS                = "aliquots"
TABLE_BATCHES                 = "batches"
TABLE_EXPERIMENTS             = "experiments"
TABLE_EXPERIMENT_ALIQUOTS     = "experiments_aliquots"
TABLE_INSTITUTIONS            = "institutions"
TABLE_PROJECT_PERMISSIONS     = "project_permissions"
TABLE_SEQUENCING_EXPERIMENTS  = "sequencing_experiments"
TABLE_SEQUENCING_PREPARATIONS = "sequencing_preparations"
TABLE_SEQUENCING_SAMPLES      = "sequencing_samples"
TABLE_SEQUENCING_SAMPLE_FILES = "sequencing_sample_files"
TABLE_SEQUENCING_STRATEGIES   = "sequencing_strategies"
TABLE_SETTINGS                = "settings"
TABLE_SESSIONS                = "sessions"
TABLE_USERS                   = "users"

# Definitions used by following definitions
ID      = "id"
USER_ID = "email"

# Remaining definitions in alphabetical order
ALIQUOT = "aliquot"
BATCH_ID = f"batch_id VARCHAR(64) REFERENCES {TABLE_BATCHES}({ID})"
CREATION_TIME = "creation_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"

DATE        = "date"
DEPARTMENT  = "department"
DESCRIPTION = "description"

EXPERIMENT = "experiment"
EXPIRATION = "expiration"

INSTITUTION = "institution"

NAME = "name"
PERMISSION = "permission"
PROJECT = "project"
RESPONSIBLE = f"responsible_person VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({USER_ID})"
SESSION_ID = "session_id"
VIRUS = "virus"

def not_implemented():
    raise RuntimeError("This method must be overwritten!")
