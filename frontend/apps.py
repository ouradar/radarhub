import os
import re
import sys
import logging

from django.apps import AppConfig
from django.conf import settings

from common import log_format
from common import colorize, colored_variables
from common.dailylog import MultiLineFormatter

logger = logging.getLogger("frontend")

worker_started = False


class FrontendConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "frontend"

    def ready(self):
        prog = " ".join(sys.argv[:3])
        if "runserver" not in prog and "daphne" not in prog:
            return

        run_main = bool(os.environ.get("RUN_MAIN", None))
        docker_app = bool(os.environ.get("DOCKER_APP", None))

        # Set up logging
        root_logger = logging.getLogger()
        if len(root_logger.handlers):
            for h in root_logger.handlers:
                h.setFormatter(MultiLineFormatter(log_format))
                h.setLevel(logging.DEBUG if settings.VERBOSE > 1 else logging.INFO)
        elif docker_app or settings.VERBOSE:
            h = logging.StreamHandler()
            h.setFormatter(MultiLineFormatter("%(levelname)-7s %(message)s"))
            logger.addHandler(h)
            logger.setLevel(logging.DEBUG if settings.VERBOSE > 1 else logging.INFO)

        # On RadarHub server running on bare metal, we expect:
        # daphne -u /run/daphne/daphne0.sock --fd 0 --access-log
        # daphne -u /run/daphne/daphne1.sock --fd 0 --access-log
        # daphne -u /run/daphne/daphne2.sock --fd 0 --access-log
        #
        # On development setup, we expect:
        # manage.py runserver 0:8000
        # manage.py runserver 0:8000
        #
        # IMPORTANT: only one of them has RUN_MAIN == "true"
        #
        # On docker-compose up, we expect:
        # manage.py runserver 0.0.0.0:8000

        if "daphne" in prog:
            prog = "daphne " + " ".join(sys.argv[1:6])
        show = colorize(prog, "teal")
        logger.info(f"{show}   {colored_variables(run_main)}")

        if "runserver" in prog and not run_main:
            return

        logger.info(colored_variables(settings.DEBUG, settings.SIMULATE, settings.VERBOSE))

        if "postgresql" in settings.DATABASES["default"]["ENGINE"]:
            logger.info("Using 🐘 \033[48;5;25;38;5;15m PostgreSQL \033[m ...")
        else:
            logger.info("Using 🪶 \033[48;5;29;38;5;15m SQLite \033[m ...")

        if "django-insecure" not in settings.SECRET_KEY:
            logger.info("Using 🔒 \033[48;5;22;38;5;15m secure \033[m secret key ...")
        else:
            logger.info("Using 🔓 \033[48;5;88;38;5;15m insecure \033[m secret key ...")

        logger.info(f"{colored_variables(settings.DATASHOP)}")

        # Django 5 discourages the use of the ORM before the app registry is ready. Hopefully, here is late enough.
        from frontend.models import Sweep

        # Make use of the DataShop to retrieve Sweep data
        Sweep.useDataShop()

        # There is an extra worker when running using manage.py runserver
        global worker_started
        if worker_started:
            logger.info(f"Already has a worker   {colored_variables(worker_started)}")
            return
        worker_started = True

        # Only one monitor is running in the backhaul process but we need to
        # have django_eventstream execute send_event for each instance of the
        # frontend process
        from .relay import Relay

        # Process instance from the command line
        if "daphne" in prog:
            tid = re.search(r"(?<=/daphne)[0-9]{1,2}(?=.sock)", prog)
            tid = f"daphne{tid[0]}" if tid else 0
        else:
            tid = 0
        relay = Relay(id=tid, logger=logger)
        logger.info("Starting relay ...")
        relay.start()

        # The rest of the tasks only need to completed by one process
        if tid != 0 and tid != "daphne0":
            return
