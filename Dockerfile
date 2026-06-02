### BUILD NOTE ###
#
# This Dockerfile uses the multi-stage build feature.
#
# The docker-compose file will target specific stages, e.g. "radarhub_backhaul" or "radarhub_radarhub" to build the services.
# The "radarhub_base" stage should contain everything that subsequent stages require to be built.
# You can run app preparation operations like collecting static files (which are required for the frontend build)
# as though you were running on the command line.
#
# You shouldn't anticipate other services being online!
# Avoid operations like database migrations. Put those in the "entrypoint.prod.sh" script instead.
#
###############
# BASE IMAGE  #
###############
# FROM python:3.12-bookworm AS radarhub_base
FROM python:3.12.12-slim-bookworm AS radarhub_base

# Prevents Python from writing pyc files to disk
ENV PYTHONDONTWRITEBYTECODE=1
# Prevents Python from buffering stdout and stderr
ENV PYTHONUNBUFFERED=1

# The canonical application directory in Docker containers
RUN mkdir /app
WORKDIR /app

# Setup python environment and install modules
COPY ./requirements.txt /app/requirements.txt
RUN pip install -U pip && \
    pip install -r requirements.txt

# Copying requirements.txt alone first allows Docker to used cached layers for
# the python module setup until requirements.txt itself changes.
#
# Copy the remainder of the application into the container.
COPY . .

# An ENTRYPOINT directive should be defined by each image which extends this one.


###################
# FRONTEND IMAGE  #
###################
FROM radarhub_base AS radarhub_frontend

# Install required system packages
RUN apt update && \
    apt install -y nodejs npm wget libldap2-dev libsasl2-dev libssl-dev && \
    rm -rf /var/lib/apt/lists/*

# Build the webpack
WORKDIR /app/frontend
RUN npm install && npm run build

# Collect the static files for the frontend to use in the "radarhub_web" stage.
WORKDIR /app
RUN python manage.py collectstatic --noinput || true

# Script to migrate database and launch radarhub frontend
ENTRYPOINT [ "/app/docker/entrypoint.frontend.sh" ]


###################
# BACKHAUL IMAGE  #
###################
FROM radarhub_base AS radarhub_backhaul

# Script to launch backhaul
ENTRYPOINT [ "/app/docker/entrypoint.backhaul.sh" ]

##################
# FIFO2DB IMAGE  #
##################
FROM radarhub_base AS radarhub_fifo2db

# Script to launch fifo2db
ENTRYPOINT [ "/app/docker/entrypoint.fifo2db.sh" ]

###################
# DATASHOP IMAGE  #
###################
FROM python:3.12-slim-bookworm AS radarhub_datashop

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install required system packages
RUN apt update && \
    apt install -y wget netcat-openbsd && \
    rm -rf /var/lib/apt/lists/*

# Only the "radar-data" module is needed in this image.
RUN pip install -U pip && \
    pip install radar-data

# Only the entrypoint script is needed to start the service.
COPY docker/entrypoint.datashop.sh /app/docker/entrypoint.datashop.sh

# Script to launch datashop
ENTRYPOINT [ "/app/docker/entrypoint.datashop.sh" ]


#######################
# RADARHUB WEB IMAGE  #
#######################
# The web service switches from using the radarhub_base image to an Nginx base image.
FROM nginx:alpine AS radarhub_web

WORKDIR /var/www/html/static

# Download and unpack maps from ARRC website
ADD https://arrc.ou.edu/static/maps.tgz .
RUN tar -xzf maps.tgz

# Remove the default configuration
RUN rm /etc/nginx/conf.d/default.conf

# Copy over the static files from the radarhub frontend image.
# "python manage.py collectstatic" ran there.
COPY --from=radarhub_frontend /var/www/html/static/ /var/www/html/static/

# We don't override the ENTRYPOINT directive for the Nginx image.
# Allows Nginx to start normally.


##############
# LDM IMAGE  #
##############
FROM rockylinux:8-minimal AS ldm

ARG VALIDATE=0

ENV GOSU_VERSION=1.19
ENV LDM_VERSION=6.15.0
ENV LDM_HOME=/home/ldm
ENV PATH=$LDM_HOME/bin:$PATH

WORKDIR $LDM_HOME

# Copy a bunch of files into the image
COPY docker/ldm-cron /var/spool/cron/ldm
COPY docker/ldm-root-bashrc /root/.bashrc
COPY docker/ldm-home-profile .profile
COPY docker/ldm-install.sh ./install_ldm.sh
COPY docker/ldm-install-root-actions.sh ./install_ldm_root_actions.sh
COPY docker/ldm-util util
COPY docker/entrypoint.ldm.sh /entrypoint.sh

RUN microdnf update -y && \
    microdnf install -y epel-release && \
    microdnf install -y wget spax gcc make git rsyslog perl man \
    libstdc++-devel libxml2-devel zlib-devel bzip2 \
    curl sudo cronie net-tools chrony procps \
    bc lsof tree parallel && \
    microdnf clean all && \
    rm -rf /var/cache/yum && \
    MACH=$(arch) && \
    case "$MACH" in aarch64|arm64) ARCH="arm64" ;; *) ARCH="amd64" ;; esac && \
    GOSU_URL="https://github.com/tianon/gosu/releases/download/$GOSU_VERSION/gosu-$ARCH" && \
    echo -e "MACH = \x1b[38;5;82m$MACH\x1b[0m   ARCH = \x1b[38;5;82m$ARCH\x1b[0m" && \
    echo -e "GOSU_URL = \x1b[38;5;82m$GOSU_URL\x1b[0m\n" && \
    # gosu install start
    curl -sSL $GOSU_URL -o /bin/gosu && \
    if [ "$VALIDATE" -eq 1 ] ; then \
        echo -e "Validating gosu download..." ; \
        curl -sSL $GOSU_URL.asc -o /tmp/gosu.asc ; \
        GNUPGHOME="$(mktemp -d)" ; \
        KEY=B42F6819007F00F88E364FD4036A9C25BF357DD4 ; \
        for server in $(shuf -e keyserver.ubuntu.com \
                                hkp://keyserver.ubuntu.com:80 ) ; do \
            gpg --batch --keyserver "$server" --recv-keys "$KEY" && break || : ; \
        done ; \
        gpg --batch --verify /tmp/gosu.asc /bin/gosu ; \
        rm -rf "$GNUPGHOME" /tmp/gosu.asc ; \
    fi ; \
    # gosu install end
    mkdir -p var/{queues,data} && \
    # misc setup
    chmod +s /sbin/crond && \
    chmod +x /bin/gosu /entrypoint.sh install_ldm.sh install_ldm_root_actions.sh && \
    ./install_ldm.sh && \
    ./install_ldm_root_actions.sh

COPY docker/ldm-runldm.sh ./bin/runldm.sh

RUN chmod +x ./bin/runldm.sh && \
    # fifoshare install
    mkdir -p misc && \
    cd misc && \
    git clone https://git.arrc.ou.edu/cheo4524/blib-sh.git && \
    git clone https://git.arrc.ou.edu/radar/fifoshare.git && \
    cd fifoshare && \
    ./run_me_first.sh && \
    make

ENTRYPOINT ["/entrypoint.sh"]

CMD ["runldm.sh"]
