# The Gatherer: Backend

The Backend is the server component of [The Gatherer](../README.md) — the data collection platform for the VirusRevolution CRC. It is a Python web application built with [FastAPI] and run with [Uvicorn], backed by a MariaDB database and an S3-compatible file store.

## What it does

- Exposes a REST API under `/api` covering users, projects, batches, infection experiments, and sequencing data.
- Protects endpoints behind session-based authentication using a `SessionManager` — see the [session module] for details.
- Stores files in a local directory or in an S3-compatible object store (e.g. the local [seaweed] instance used by the development environment).
- Serves the built [Frontend] static files (such as `index.html`) from the Frontend `dist` directory, so the complete application can be served from a single port.
- Ships configuration (database, SMTP, web server, logging, storage) through a single `config.yml`.

## Project layout

```text
Backend/
├── api/                    # Top-level API router
├── batches/                # Batch endpoints
├── config/                 # Loading of config.yml
├── constants/              # Shared constants
├── database/               # Data access layer
│   ├── mariadb/            # MariaDB implementation (mixins per domain)
│   └── *_api.py            # Per-domain access (files, users, projects, …)
├── filestore/              # File storage: local filesystem and S3 store
├── frontend/               # Serves the built Frontend static files
├── infection_experiments/  # Infection experiment endpoints
├── message/                # Message templates
├── model/                  # Data models (users, projects, requests, …)
├── project_manager/        # Project endpoints
├── sequencing/             # Sequencing endpoints
├── session/                # Session management and endpoint protection
├── user/                   # User endpoints
├── utils/                  # Helpers (e.g. logging setup)
├── server.py               # Application entry point
├── config.yml.template     # Template for the local config.yml
└── README.md
```

## API surface

The routers registered in `server.py` are mounted under the following prefixes:

| Prefix            | Module                  | Responsibility                              |
| ----------------- | ----------------------- | ------------------------------------------- |
| `/api`            | `api`                   | Top-level endpoints (batches, aliquots, experiments, virus search) |
| `/api/batch`      | `batches`               | Batch management                            |
| `/api/file`       | `filestore`             | File metadata and file access               |
| `/api/infection`  | `infection_experiments` | Infection experiments                       |
| `/api/project`    | `project_manager`       | Project management                          |
| `/api/session`    | `session`               | Login, logout, and session handling         |
| `/api/sequencing` | `sequencing`            | Sequencing data                             |
| `/api/user`       | `user`                  | User account endpoints                      |

Everything else (paths not starting with `/api`) is served as static frontend content.

## Authentication

Endpoints that require a logged-in user opt into protection by depending on the `SessionManager`; the `SessionData` injected by the dependency carries the session's information. See the [session module] documentation for the exact pattern to use when protecting a new endpoint.

Administrators are listed in the `admin_users` section of `config.yml`.

## Configuration

The service is configured via a `config.yml` file in this directory. Create it from the provided template:

```bash
cp config.yml.template config.yml
```

Sections of the configuration file:

| Section        | Purpose                                                             |
| -------------- | ------------------------------------------------------------------- |
| `db`           | MariaDB connection (hosts, user, password, database, port)          |
| `smtp`         | SMTP credentials (host, port, user, password)                       |
| `web`          | Bind address, port, and base URL of the web server                  |
| `logging`      | Log levels (root and per-logger, e.g. `MariaDB`)                     |
| `admin_users`  | List of user accounts with administrator rights                     |
| `storage.s3`   | S3-compatible store (endpoint URL, credentials, region)             |

> [!NOTE]
> The values in `config.yml` are also consumed by the root `Makefile`: the database name, user, and password must match what the database container is initialized with, and the S3 endpoint/credentials must match the local S3 container. Keep them consistent — see the root [README](../README.md).

## Running the Backend

### Inside the development environment (recommended)

The root [README](../README.md) provides make targets that start the whole stack (database, S3, and a container running both Frontend and Backend):

```bash
make db_init   # once, on first run
make           # starts everything
```

### Outside a container (e.g. from an IDE)

Useful for debugging. From the repository root:

```bash
make local_frontend   # Frontend dev server on :5173
make local_database   # database container
```

Then, from this directory:

```bash
python server.py
```

The server binds to the address and port configured under `web` in `config.yml` (default `0.0.0.0:8000`).

[FastAPI]: https://fastapi.tiangolo.com
[Frontend]: ../Frontend/README.md
[README]: ../README.md
[Uvicorn]: https://www.uvicorn.org
[seaweed]: https://github.com/seaweedfs/seaweedfs
[session module]: session/README.md