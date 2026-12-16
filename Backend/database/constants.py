TABLE_ALIQUOTS      = "aliquots"
TABLE_BATCHES       = "batches"
TABLE_EXPERIMENTS   = "experiments"
TABLE_EXPERIMENT_ALIQUOTS = "experiments_aliquots"
TABLE_FILES               = "files"
TABLE_INFECTION_BATCHES   = "infection_batche_details"
TABLE_INFECTION_SAMPLES   = "infection_samples"
TABLE_INFECTION_SAMPLE_FILES = "infection_sample_files"
TABLE_NANOPARTICLE_BATCH_DETAILS = "nanoparticle_batch_details"
TABLE_NANOPARTICLE_EXPERIMENT_SETUP = "nanoparticle_experiment_setup"
TABLE_NANOPARTICLE_SAMPLES = "nanoparticle_samples"
TABLE_INSTITUTIONS        = "institutions"
TABLE_PROJECT_PERMISSIONS = "project_permissions"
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
AGE         = "age" # seconds
ALIQUOT     = "aliquot"
ALIQUOT_REF = f"{ALIQUOT} VARCHAR(64) NOT NULL REFERENCES {TABLE_ALIQUOTS}({ID})"
ANTIBIOTICS = "antibiotics"

BATCH_ID        = "batch_id"
BATCH_NUMBER    = "batch_number"
BATCH_PREP_DATE = "batch_prep_date"
BATCH_REF       = f"{BATCH_ID} VARCHAR(64) NOT NULL REFERENCES {TABLE_BATCHES}({ID})"

CELL_CULTURE_PASSAGE = "cell_culture_passage"
CONCENTRATION        = "concentration" # ng/µl
CONTAMINATION        = "contamination"
CREATION_TIME        = "creation_time"
CREATION_TIME_COLUMN = f"{CREATION_TIME} TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"
CULTURE_MEDIUM       = "culture_medium"

DATE        = "date"
DEPARTMENT  = "department"
DESCRIPTION = "description"

EXPIRATION      = "expiration"
EXPERIMENT_REF  = f"{EXPERIMENT_ID} VARCHAR(64) NOT NULL REFERENCES {TABLE_EXPERIMENTS}({ID}) ON DELETE CASCADE"
EXTRACTION_METHOD = "extraction_method"

FILE     = "file"
FILE_REF = f"{FILE} VARCHAR(255) NOT NULL REFERENCES {TABLE_FILES}({ID}) ON DELETE CASCADE"
HASH                  = "hash"
HOST_SPECIES          = "host_species"
HOST_TISSUE_CELL_TYPE = "host_tissue_cell_type"

IDENTITY_METHODS = "identity_methods"
I1               = "i1"
I2               = "i2"
INSTITUTION      = "institution"

LIBRARY_PREP = "library_preparation"

MATERIAL_TYPE   = "material_type"
MATERIAL_VOLUME = "material_volume"
MOI             = "moi"

NAME   = "name"
NOTES  = "notes"
NUMBER = "number"

PERMISSION     = "permission"
PHYSICAL_STATE = "physical_state"
PROJECT        = "project"

R1                    = "r1"
R2                    = "r2"
RATIO_260_280         = "ratio_260_280"
RATIO_260_230         = "ratio_260_230"
RECONSTITUTION_METHOD = "reconstitution_method"
RESPONSIBLE           = "responsible_person"
RESPONSIBLE_REF       = f"{RESPONSIBLE} VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({ID}) ON DELETE CASCADE"
RUN_ID                = "run_id"

SAMPLE         = "sample"
SAMPLE_REF_SEQ = f"{SAMPLE} VARCHAR(255) NOT NULL REFERENCES {TABLE_SEQUENCING_SAMPLES}({ID}) ON DELETE CASCADE"
SAMPLE_REF_INF = f"{SAMPLE} BIGINT NOT NULL REFERENCES {TABLE_INFECTION_SAMPLES}({ID})  ON DELETE CASCADE"
SEQUENCER      = "sequencer"
SESSION_ID     = "session_id"
STORAGE        = "storage"
STORAGE_SPEC   = "storage_spec"

TITER              = "titer"
TITLE              = "title"
TOTAL_VOLUME       = "total_volume"
TREATMENT          = "treatment"
TREATMENT_GENOTYPE = "treatment_genotype"

UPLOADER           = "uploader"
UPLOADER_REF       = f"{UPLOADER} VARCHAR(255) NOT NULL REFERENCES {TABLE_USERS}({ID}) ON DELETE CASCADE"

VIRUS         = "virus"
VIRUS_SPECIES = "virus_species"
VIRUS_STRAIN  = "virus_strain"

def not_implemented():
    raise RuntimeError("This method must be overwritten!")
