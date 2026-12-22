PROJECT=the-gatherer
DB_ROOT_PASS=$$(yq -r .local_database.root_pass config.yml)
STORAGE=$$(yq -r .storage config.yml)
DB_PORT=$$(yq -r .ports.database config.yml)
FRONT_PORT=$$(yq -r .ports.frontend config.yml)
BACK_PORT=$$(yq -r .ports.backend config.yml)

default: development_environment
restart: clean db_init local_frontend

################################################################

# stops all running containers related to the project
clean:
	podman rm -f ${PROJECT}-db ${PROJECT}-web ${PROJECT}-s3

# halts running instance of MARIADB, relaunches and initializes MARIADB
db_init: db_stop local_database
	@DB=$$(yq -r .db.database Backend/config.yml); \
	USER=$$(yq -r .db.user Backend/config.yml); \
	PASS=$$(yq -r .db.password Backend/config.yml); \
	echo "create database $${DB}; use $${DB}; grant all privileges on $${DB}.* to '$${USER}'@'%' identified by '$${PASS}'; flush privileges; exit;" | podman exec -ti ${PROJECT}-db mariadb -u root -p${DB_ROOT_PASS}

# stops running MARIADB
db_stop:
	-podman rm -f ${PROJECT}-db

# run a development environment, consisting of a database container and the software in a container
development_environment: local_database local_s3 local_webservice

# build a container image to run the code in
image:
	podman build -t ${PROJECT} .

# launch the database for local development in a container
local_database: local_storage network
	-@podman run --name ${PROJECT}-db \
		 --env MARIADB_ROOT_PASSWORD=${DB_ROOT_PASS} \
		 --volume ${STORAGE}/mariadb:/var/lib/mysql:Z \
		 --network ${PROJECT}-net \
		 -p ${DB_PORT}:3306 \
		 --detach docker.io/mariadb:latest \
	&& sleep 5

local_frontend: image
	@podman run --name ${PROJECT}-web \
	  --replace \
	  --volume $$(pwd):/opt/crc \
	  --network ${PROJECT}-net \
	  -p 0.0.0.0:${FRONT_PORT}:5173 \
	  -ti ${PROJECT} npm run dev -- --host

# make sure the storage directory exists
local_storage:
	mkdir -p ${STORAGE}/mariadb ${STORAGE}/s3

# run the code in a container image
local_webservice: image
	@podman run --name ${PROJECT}-web \
	  --replace \
	  --volume $$(pwd):/opt/crc \
	  --network ${PROJECT}-net \
	  -p ${FRONT_PORT}:5173 \
	  -p ${BACK_PORT}:8000 \
	  -ti ${PROJECT}

# create network to link containers. Fail over id it already exists
network:
	-podman network create ${PROJECT}-net

local_s3: local_storage network
	@podman run --name ${PROJECT}-s3 \
		--replace \
		--volume ${STORAGE}/s3:/data \
	    --network ${PROJECT}-net \
	    -p 127.0.0.1:8333:8333 \
	    -p 12535:12535 \
		--env AWS_ACCESS_KEY_ID=$$(yq -r .storage.s3.key_id Backend/config.yml) \
		--env AWS_SECRET_ACCESS_KEY=$$(yq -r .storage.s3.secret Backend/config.yml) \
		--detach docker.io/chrislusf/seaweedfs

db_access:
	@podman exec -ti ${PROJECT}-db mariadb -u $$(yq -r .db.user Backend/config.yml) -p$$(yq -r .db.password Backend/config.yml) $$(yq -r .db.database Backend/config.yml)