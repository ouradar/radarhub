#!/bin/bash

docker compose -f docker-compose.frontend.yml -d up
docker cp radarhub-frontend-1:/app/frontend/static/frontend/ ~/app/frontend/static/
if [ ! -d ~/app/frontend/static/maps ]; then
    docker cp radarhub-frontend-1:/app/frontend/static/maps/ ~/app/frontend/static/
fi

# cd frontend
# npm update
# npm prune
# npm run build
# cd -

# cd reporter
# make -B
# cd -
