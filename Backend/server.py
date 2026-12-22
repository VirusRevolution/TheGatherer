import uvicorn
from api.api                   import API
from batches.api               import BatchApi
from config.config             import config
from database.mariadb.maria_db import MariaDB
from electronmicroscopy.api    import ElectronMicroscopyAPI
from logging                   import DEBUG, getLogger
from fastapi                   import FastAPI
from fastapi.middleware.cors   import CORSMiddleware

from filestore.api import FileApi
from filestore.s3_store import S3Store
from frontend.handler          import Frontend
from infection_experiments.api import InfectionExperimentAPI
from nanoparticle.api            import NanoparticleAPI
from project_manager.api       import ProjectManager
from sequencing.api            import SequencingAPI
from session.api               import SessionAPI
from session.manager           import SessionManager
from user.api                  import UserAPI
from utils.logging_extension   import add_logging_level, setup_logging

LOG = getLogger("server")

if __name__ == "__main__":
    add_logging_level('TRACE', DEBUG-5)
    setup_logging()

    options = {
        "host": config.web.bind_address,
        "port": config.web.port,
#        "reload": True,
        "log_level": "info",
        "log_config": None
    }

    database = MariaDB()
    session_manager = SessionManager(database)
    s3 = S3Store()
    app = FastAPI()
    app.include_router(API(),                                     prefix="/api")
    app.include_router(BatchApi(session_manager, database),       prefix="/api/batch")
    app.include_router(ElectronMicroscopyAPI(session_manager, database, database, database, s3), prefix="/api/electronmicroscopy")
    app.include_router(FileApi(session_manager, database, database, s3), prefix="/api/file")
    app.include_router(InfectionExperimentAPI(session_manager, database, database, database, s3), prefix="/api/infection")
    app.include_router(NanoparticleAPI(session_manager, database, database, database, s3), prefix="/api/nanoparticle")
    app.include_router(ProjectManager(session_manager, database), prefix="/api/project")
    app.include_router(SessionAPI(session_manager),               prefix="/api/session")
    app.include_router(SequencingAPI(session_manager, database, database, database, s3), prefix="/api/sequencing")
    app.include_router(UserAPI(session_manager, database),        prefix="/api/user")
    app.include_router(Frontend(),                                prefix="")
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=".*",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
    )
    LOG.info("Starting webserver…")

    uvicorn.run(app, **options)
