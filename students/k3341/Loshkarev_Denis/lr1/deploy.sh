#!/bin/bash

set -e

source .env.deploy

echo "====================================="
echo "FIND PROJECT IMAGES"
echo "====================================="

IMAGES=$(docker images --format "{{.Repository}}:{{.Tag}}" | grep "^${PROJECT_PREFIX}")

if [ -z "$IMAGES" ]; then
  echo "No images found with prefix: ${PROJECT_PREFIX}"
  exit 1
fi

echo "$IMAGES"

echo "====================================="
echo "SAVE IMAGES"
echo "====================================="

docker save $IMAGES -o images.tar

echo "====================================="
echo "BACKUP VOLUMES"
echo "====================================="

rm -rf .deploy_volumes
mkdir -p .deploy_volumes

for VOLUME in $(docker volume ls --format "{{.Name}}" | grep "^${PROJECT_PREFIX}"); do
  echo "Backup volume: $VOLUME"

  docker run --rm \
    -v ${VOLUME}:/from \
    -v $(pwd)/.deploy_volumes:/backup \
    alpine \
    tar czf /backup/${VOLUME}.tar.gz -C /from .
done

echo "====================================="
echo "PREPARE SERVER"
echo "====================================="

ssh ${SERVER_USER}@${SERVER_HOST} "mkdir -p ${REMOTE_DIR}"

echo "====================================="
echo "COPY FILES"
echo "====================================="

scp docker-compose.yml ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/
scp .env ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/
scp images.tar ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/

scp .deploy_volumes/*.tar.gz \
  ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/

echo "====================================="
echo "DEPLOY"
echo "====================================="

ssh ${SERVER_USER}@${SERVER_HOST} << EOF

set -e

cd ${REMOTE_DIR}

echo "STOP OLD CONTAINERS"

docker compose down || true

echo "LOAD IMAGES"

docker load -i images.tar

echo "RESTORE VOLUMES"

for FILE in *.tar.gz; do

  VOLUME=\$(basename \$FILE .tar.gz)

  echo "Restore volume: \$VOLUME"

  docker volume rm \$VOLUME || true

  docker volume create \$VOLUME

  docker run --rm \
    -v \$VOLUME:/to \
    -v ${REMOTE_DIR}:/backup \
    alpine \
    sh -c "cd /to && tar xzf /backup/\$FILE"

done

echo "START PROJECT"

docker compose up -d

EOF

echo "====================================="
echo "DEPLOY FINISHED"
echo "====================================="
