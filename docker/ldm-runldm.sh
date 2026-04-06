#!/bin/bash

function cecho() {
    echo -e "\033[38;5;220m$@\033[0m"
}

# limit max number of open files to force pqact to close open file descriptors.
ulimit -n 1024

set -e
# set -x

# cecho "USER = ${USER}"
cecho "PATH = ${PATH}"

trap "echo TRAPed signal" HUP INT QUIT KILL TERM

/usr/sbin/crond

regutil -s docker.localhost.local /hostname

if [ ! -f ${LDM_HOME}/var/queues/ldm.pq ]
then
    cecho "The product queue file ${LDM_HOME}/var/queues/ldm.pq does not exist. Making a new queue ..."
    ldmadmin mkqueue
else
    # queue exists, test queue "sanity"
    cecho "Checking existing product queue with 'pqcat'"
    pqcat -l- -s && pqcheck -F
    if [ $? -eq 0 ]
    then
        cecho "Using existing LDM product queue."
        touch ${LDM_HOME}/var/queues/ldm.pq
    else
        echo "Product queue appears corrupt. Deleting and rebuilding."
        ldmadmin delqueue
        ldmadmin mkqueue
    fi
fi

# Create a FIFOShare
${LDM_HOME}/misc/fifoshare/fifoshare -q /var/tmp/incoming.fifo -l ${LDM_HOME}/var/logs/fifoshare.log &

# In case of unclean shutdown, remove pid and lock files
cecho "Running 'ldmadmin clean'."
ldmadmin clean
for d in "${LDM_HOME}/var/" "${LDM_HOME}/var/queues/"
do
    cecho "Listing ${d} ..."
    ls -al ${d}
done
cecho "Peeking the queue ..."
hexdump -n 128 ${LDM_HOME}/var/queues/ldm.pq | while read line; do
   echo -e "\033[38;5;40m${line}\033[0m"
done
cecho "Starting LDM..."
ldmadmin start
cecho "LDM is running."

# never exit
while true; do sleep 10000; done

# ldmadmin watch

#sleep 10

#echo ""
#echo ""
#echo "Hit [RETURN] to exit"
#read
