# The Gatherer
This repository aims to develop a data collection platform for the VirusRevolution CRC

It contains two subprojects: [Backend] and [Frontend]

## Container-driven development

For local development you can launch all parts (Frontend + Backend + Database) in a container. 

### Prerequisites

To launch the two containers (Code + DB), you need to install the following tools:

* [podman] - container runtime
* [yq] to read configuration from yaml files (should be available from you distributions package repository)
* [make] for orchestration (should be available from you distributions package repository) 

> We use a Makefile instead of a `compose.yaml` because with that, we can read configuration from config.yml, which is not possible (?) with compose alone.

## Provide configuration

Copy the file `config.yml.template` to `config.yml`in the repository root and edit it to fulfill your needs.

The same needs to be done for `config.yml.template` in the **Backend** directory.

## First time _Database initialization_

If you run the containers the first time, you will need to initialize the database in the corresponding container.

Then launch `m̀ake db_init` in a terminal at the root of the repository.

This will

* spin up the database container
* create the database configured on [Backend/config.yml]
* create a user with password as configured in [Backend/config.yml]
* grant access to the created database to the corresponding user

## Starting the _Database_ later

After the Database has been initialized, executing `m̀ake local_database` is sufficient to re-launch the database without initializing it again

## Start S3 service for development

As the Software is intended to finally store files in S3 buckets, an corresponding implementation was added in [Backend/filestore/s3_store](Backend/filestore/s3_store.py).
To make use of this during development, it is possible to launch a local S3 service ([seaweed]) in a podman container: `make local_s3`.

The seaweed container uses the storage path from the [config.yml] in the repository root and the credentials from [Backend/config.yml].

This service is also spawned, when `make` is called without other arguments.

## Starting the _Frontend_ in development mode

When you want to run the Backend from the IDE of you choice and only need to run the **Frontend** in a container, you can issue `make local_frontend` from a terminal at the repository root.

This will launch a new container *the_gatherer_db*, mount the Frontend directory into it and run `npm run dev` within the container. The npm process then launches a local webserver at port 5173, so that you can access the frontend at http://localhost:5173.
Any edits to files in the Frontend directory will be reflected at the browser.

After that, you can launch the code _locally_ (non containerized) by running `python server.py` in the Backend directory.

## Starting _Frontend_ and _Backend_ in container

To launch both, a development instance of the _Frontend_ and the _Backend_ in a container, launch `make local_webservice`.

The Backend will be run at http://localhost:8000 (presenting the latest compiled frontend version), while the development instance of the Frontend will be available at http://localhost:5173. 

## Launch Database, S3 service, Backend, and Frontend with one command

* open a terminal at the project root
* issue `make`
    * this will create a podman network *the_gatherer_net*, so the containers can communicate with each other
    * launch [mariadb] in a container
    * launch [seaweed] in a container
    * build an image containing a python runtime
    * launch a container with the python runtime and the code mounted into it 

[Backend]: Backend
[Backend/config.yml]: Backend/config.yml
[config.yml]: config.yml
[Frontend]: Frontend
[make]: https://www.gnu.org/software/make
[mariadb]: https://mariadb.org
[podman]: https://podman.io
[seaweed]: https://github.com/seaweedfs/seaweedfs
[yq]: https://github.com/kislyuk/yq
