#!/bin/bash

#if [ $# -ne 1 ]; then
#    echo "Usage: $0 <stack-name>"
#    exit 1
#fi

if [ "$1" == "up" ]; then
    sudo cp /etc/nginx/sites-available/radarhub /etc/nginx/sites-enabled/
    sudo systemctl restart nginx
else
    sudo rm /etc/nginx/sites-enabled/radarhub
    sudo systemctl restart nginx
fi
