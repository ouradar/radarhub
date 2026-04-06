#!/usr/bin/env bash

cd /app

if [ -p /mnt/radarhub.fifo ]; then
    rm /mnt/radarhub.fifo
fi
mkfifo /mnt/radarhub.fifo
# python fifo2db.py -d ${RH_DATASHOP_HOST} -p /mnt/radarhub.fifo
python fifo2db.py -d ${RH_DATASHOP_HOST} ${RH_LDM_HOST}:9000
