TABLE_ALIQUOTS      = "aliquots"
TABLE_BATCHES       = "batches"
TABLE_EXPERIMENTS   = "experiments"
TABLE_EXPERIMENT_ALIQUOTS = "experiments_aliquots"
TABLE_INSTITUTIONS  = "institutions"
TABLE_PROJECT_PERMISSIONS = "project_permissions"
TABLE_SEQUENCING_EXPERIMENTS  = "sequencing_experiments"
TABLE_SEQUENCING_PREPARATIONS = "sequencing_preparations"
TABLE_SEQUENCING_SAMPLES      = "sequencing_samples"
TABLE_SEQUENCING_SAMPLE_FILES = "sequencing_sample_files"
TABLE_SEQUENCING_STRATEGIES   = "sequencing_strategies"
TABLE_SETTINGS      = "settings"
TABLE_SESSIONS      = "sessions"
TABLE_USERS         = "users"

# Definitions used by following definitions
EXPERIMENT_ID = "experiment_id"
ID      = "id"
USER_ID = "email"

# Remaining definitions in alphabetical order
AGE     = "age" # seconds
ALIQUOT = "aliquot"
ALIQUOT_REF = f"{ALIQUOT} VARCHAR(64) REFERENCES {TABLE_ALIQUOTS}({ID})"
BATCH_ID = "batch_id"
BATCH_REF = f"{BATCH_ID} VARCHAR(64) REFERENCES {TABLE_BATCHES}({ID})"

CONCENTRATION        = "concentration" # ng/µl
CREATION_TIME        = "creation_time"
CREATION_TIME_COLUMN = f"{CREATION_TIME} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"

DATE        = "date"
DEPARTMENT  = "department"
DESCRIPTION = "description"

EXPIRATION      = "expiration"
EXPERIMENT_REF  = f"{EXPERIMENT_ID} VARCHAR(64) REFERENCES {TABLE_SEQUENCING_EXPERIMENTS}({ID}) ON DELETE CASCADE"
EXTRACTION_METHOD = "extraction_method"

HASH                  = "hash"
HOST_SPECIES          = "host_species"
HOST_TISSUE_CELL_TYPE = "host_tissue_cell_type"

I1          = "i1"
I2          = "i2"
INSTITUTION = "institution"

LIBRARY_PREP = "library_preparation"

MATERIAL_TYPE = "material_type"
MOI           = "moi"

NAME   = "name"
NOTES  = "notes"
NUMBER = "number"

PERMISSION = "permission"
PROJECT    = "project"

R1                 = "r1"
R2                 = "r2"
RATIO_260_280      = "ratio_260_280"
RATIO_260_230      = "ratio_260_230"
RESPONSIBLE        = "responsible_person"
RESPONSIBLE_COLUMN = f"{RESPONSIBLE} VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({ID})"
RUN_ID             = "run_id"

SAMPLE_ID     = "sample_id"
SEQUENCER     = "sequencer"
SESSION_ID    = "session_id"

TITLE              = "title"
TOTAL_VOLUME       = "total_volume"
TREATMENT_GENOTYPE = "treatment_genotype"

VIRUS         = "virus"
VIRUS_SPECIES = "virus_species"
VIRUS_STRAIN  = "virus_strain"


def not_implemented():
    raise RuntimeError("This method must be overwritten!")
