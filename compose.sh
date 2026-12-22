#!/bin/bash

#service docker start

read -p "Enter up/down (or down -v):" status

if [ $status = "up" ]; then
	docker network create network_Lending_DWH_project 2>/dev/null || true
	echo "network_Lending_DWH_project is created"
	echo "containers up..."
	docker compose -f ./airflow/docker-compose.yml up -d
	docker compose -f ./source_oltp/docker-compose.yml up -d --wait
	#docker compose -f ./fake_data/docker_service/docker-compose.yml up -d --build
	docker compose -f ./target_dwh/docker-compose.yml up -d
	docker compose -f ./spark/docker-compose.yml up -d
	docker compose -f ./minio/docker-compose.yml up -d
	docker volume prune -f
	
	echo "up success"

elif [ $status = "down" ]; then
	echo "containers down..."
	docker compose -f ./airflow/docker-compose.yml down
	#docker compose -f ./fake_data/docker_service/docker-compose.yml down
	docker compose -f ./source_oltp/docker-compose.yml down
	docker compose -f ./target_dwh/docker-compose.yml down
	docker compose -f ./spark/docker-compose.yml down
	docker compose -f ./minio/docker-compose.yml down
	docker volume prune -f
	echo "down success"
	docker network rm network_Lending_DWH_project 2>/dev/null || true
	echo "network_Lending_DWH_project is removed"

else
    echo "containers down -v..."
	docker compose -f ./airflow/docker-compose.yml down -v
	#docker compose -f ./fake_data/docker_service/docker-compose.yml down -v
	docker compose -f ./source_oltp/docker-compose.yml down -v
	docker compose -f ./target_dwh/docker-compose.yml down -v
	docker compose -f ./spark/docker-compose.yml down -v
	docker compose -f ./minio/docker-compose.yml down -v
	docker volume prune -f
	echo "down -v success"
	docker network rm network_Lending_DWH_project 2>/dev/null || true
	echo "network_Lending_DWH_project is removed"
fi
