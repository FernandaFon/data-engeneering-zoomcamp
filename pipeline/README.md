
# Runs a image of postgres in docker
docker run -it --rm \
--network=pg-network \
--name pgdatabase \
  -e POSTGRES_USER="root" \
  -e POSTGRES_PASSWORD="root" \
  -e POSTGRES_DB="ny_taxi" \
  -v ny_taxi_postgres_data:/var/lib/postgresql \
  -p 5432:5432 \
  postgres:18

# uv run pgcli -h localhost -p 5432 -u root -d ny_taxi
-- connects pgcli from our machine to a container running postgres in port 5432

# docker ps -a
-- To see all the containers, even the stopped ones.

# Runs our dockerfile which has the commands to run our pipeline 'data_ingest'
docker run -it --rm \
--network=pipeline_default \
--name taxi_ingest \
taxi_ingest:v001 \
  --pg-user=root \
  --pg-pass=root \
  --pg-host=pgdatabase \
  --pg-port=5432 \
  --pg-db=ny_taxi \
  --target-table=yellow_taxi_trips

# run pgadmin to have a better interface to query the data we ingested in our postgres
docker run -it \
  -e PGADMIN_DEFAULT_EMAIL="admin@admin.com" \
  -e PGADMIN_DEFAULT_PASSWORD="root" \
  -v pgadmin_data:/var/lib/pgadmin \
  -p 8085:80 \
  --network=pg-network \
  --name pgadmin \
  dpage/pgadmin4

# Run http://localhost:8085 in Browser

# Everything inside docker compose runs on the same network so we don't need to declare the network in docker compose
