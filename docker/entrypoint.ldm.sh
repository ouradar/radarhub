#!/bin/bash

set -e

# set umask:
umask 0002

if [ "$1" = "runldm.sh" ]; then

    USER_ID=${LDM_USER_ID:-1000}
    GROUP_ID=${LDM_GROUP_ID:-1000}

    USERNAME=${LDM_USERNAME:-ldm}

    echo -e "USERNAME = $USERNAME   LDM_HOME = $LDM_HOME"
    echo -e "PATH = $PATH"

    ###
    # LDM user
    ###
    groupadd -r ${USERNAME} -g ${GROUP_ID} && \
    useradd -u ${USER_ID} -g ${USERNAME} -s /bin/bash -c "LDM User" -M ${USERNAME}
    usermod -a -G root ${USERNAME}

    # All of this is to avoid chowning -R var/data which will take too long if there is a lot of data
    for i in /. /var /var/data /var/queues /var/logs
    do
        j=${LDM_HOME}$i
        if [ -d "$j" ]; then
            chown ${USERNAME}:${USERNAME} "$j"
            chmod 775 "$j"
        fi
    done

    # add group permissions to product queue
    chmod 775 ${LDM_HOME}/var/queues
    if [ -f ${LDM_HOME}/var/queues/ldm.pq ]; then
        chmod 664 ${LDM_HOME}/var/queues/ldm.pq
    fi

    # chown everything in ${LDM_HOME} except var/data which will take too long
    cd ${LDM_HOME} && chown -R ${USERNAME}:${USERNAME} $(ls -A | awk '{if($1 != "var"){ print $1 }}')
    # deal with cron for user ldm
    if [ -f /var/spool/cron/ldm ]; then
        if ! [[ "ldm" == "${USERNAME}" ]]; then
            mv /var/spool/cron/ldm /var/spool/cron/${USERNAME}
        fi
        chown ${USERNAME}:${USERNAME} /var/spool/cron/${USERNAME} && chmod 600 /var/spool/cron/${USERNAME}
    fi

    chown root ${LDM_HOME}/bin/hupsyslog ${LDM_HOME}/bin/ldmd
    chmod 4755 ${LDM_HOME}/bin/hupsyslog ${LDM_HOME}/bin/ldmd
    sync

    # Workaround for situation where gosu does not work
    if [ -z "${USERNAME}" ]; then
        echo -e "Running as \033[38;5;15;48;5;124 root \033[0m"
        exec "$@"
    else
        echo -e "Running as \033[38;5;220;48;5;238m ${USERNAME} \033[0m"
        exec gosu ${USERNAME} "$@"
    fi
fi

exec "$@"
