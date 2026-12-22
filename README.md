# The Gatherer
This repository aims to develop a data collection platform for the VirusRevolution CRC

It contains two subprojects: [Backend] and [Frontend]

Keep the following consistent between the two files (the `Makefile` and the Backend rely on this):

- The database name, user and password in `Backend/config.yml` must match what the database container is initialized with (the `Makefile` reads them from `Backend/config.yml`).
- The S3 endpoint/credentials in `Backend/config.yml` must match the local S3 (seaweed) container.

## Quick start

Work from the root of the repository.

1. **Provide configuration** (see [How configuration works](#how-configuration-works)).
2. **Initialize the database** (first run only):

   ```bash
   make db_init
   ```

   This starts the MariaDB container and creates the database and user defined in `Backend/config.yml`.

3. **Start the full development environment**:

   ```bash
   make
   ```

   This brings up the database, the local S3 service, and a container running both the Frontend and the Backend.

4. **Open the app in your browser**:

   - Frontend (development server with hot reload): <http://localhost:5173>
   - Backend (serves the built frontend): <http://localhost:8000>

The ports above are the defaults from the root `config.yml`. If you change `ports.frontend` or `ports.backend` there, use those values instead.

## Make targets

All commands are run from the repository root.

| Command | What it does |
| --- | --- |
| `make` | Starts the complete development environment: creates the podman network, launches the database and the local S3 container, builds the code image, and starts a container with both Frontend and Backend. (This is the `development_environment` target.) |
| `make db_init` | First-time database setup: stops any running database, launches the database container, then creates the database and user from `Backend/config.yml` and grants them access. |
| `make local_database` | (Re)starts the database container **without** re-initializing it. Use this on every run after the initial `db_init`. |
| `make local_s3` | Starts the local S3-compatible [seaweed] container used by the [Backend/filestore/s3_store](Backend/filestore/s3_store.py) module. Uses the storage path from the root `config.yml` and the credentials from `Backend/config.yml`. |
| `make local_frontend` | Starts **only** the Frontend in a container (useful when you run the Backend from your IDE). Mounts the `Frontend/` directory and runs `npm run dev`, so edits are reflected in the browser at <http://localhost:5173>. |
| `make local_webservice` | Starts both the Frontend (dev server on `:5173`) and the Backend (`:8000`) in a container. |
| `make image` | Builds the container image containing the Python runtime (used by the `local_*` targets). |
| `make clean` | Stops and removes all project containers (`the_gatherer_db`, `the_gatherer_web`, `the_gatherer_s3`). |
| `make restart` | Runs `clean`, then `db_init`, then `local_frontend`. |
| `make db_access` | Connects to the running database with psql using the credentials from `Backend/config.yml`.|

## Running the Backend outside a container

If you prefer to run the Backend directly (e.g. from your IDE for debugging) while the Frontend stays in a container:

1. Start the Frontend in a container: `make local_frontend`.
2. Start the database: `make local_database` (after the initial `make db_init`).
3. From the `Backend/` directory, run the service locally:

   ```bash
   python server.py
   ```

The Frontend remains available at <http://localhost:5173>.

## Troubleshooting

- **Port already in use** – change the relevant port in the root `config.yml` (`ports.database`, `ports.frontend`, or `ports.backend`), or stop whatever is using the port.
- **First run fails before `db_init`** – always run `make db_init` once before `make`, so the database and user exist.
- **Stale state** – run `make clean` to remove all containers, then restart with `make`.
- **`yq` not found** – install it from your package repository or [yq].

[Backend]: Backend
[Backend/config.yml]: Backend/config.yml
[Backend/filestore/s3_store]: Backend/filestore/s3_store.py
[config.yml]: config.yml
[Frontend]: Frontend
[make]: https://www.gnu.org/software/make
[mariadb]: https://mariadb.org
[podman]: https://podman.io
[seaweed]: https://github.com/seaweedfs/seaweedfs
[yq]: https://github.com/kislyuk/yq
