#!/usr/bin/env bash

cd /app

datashop -H 0.0.0.0 -p ${RH_DATASHOP_PORT} -c 4
