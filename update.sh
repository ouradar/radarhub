#!/bin/bash

# docker compose -f docker-compose.frontend.yml -d up
if [ -z $(docker ps | grep radarhub-web) ]; then
    result=$(wget --no-verbose --tries=1 --spider http://localhost:8000/ 2>&1 | grep "200 OK")
    if [ -z "$result" ]; then
        echo "RadarHub is not running, skipping frontend update"
        exit 0
    fi
    docker cp radarhub-frontend-1:/app/frontend/static/frontend/ ~/app/frontend/static/
fi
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
