import re
import json
import redis
import logging
import threading

from django.conf import settings
from django_eventstream import send_event
from common import colored_variables, pretty_object_name
from common.util import get_redis_host_port

logger = logging.getLogger("frontend")


class Relay:
    host, port = get_redis_host_port(settings)

    def __init__(self, **kwargs):
        global logger
        logger = kwargs.get("logger", logging.getLogger("frontend"))
        self.id = kwargs.get("id", "-")
        self.name = pretty_object_name("Relay", self.id)
        self.channel = "sse-relay"
        self.thread = None
        self._stop = threading.Event()

    def _runloop(self):
        logger.info(f"{self.name} Started   {colored_variables(self.host, self.port)}")
        relay = redis.Redis(
            host=self.host,
            port=self.port,
            db=0,
            socket_timeout=5,
            socket_connect_timeout=5,
            health_check_interval=10,
            decode_responses=True,
        )

        pubsub = relay.pubsub()
        pubsub.subscribe(self.channel)

        try:
            while not self._stop.is_set():
                message = pubsub.get_message(timeout=1)
                if not message or message["type"] != "message":
                    continue
                data = json.loads(message["data"])
                items = data.get("items", [])
                logger.debug(f"{self.name} {colored_variables(items)}")
                pathway = data.pop("pathway")
                send_event("sse", pathway, data)
        finally:
            try:
                pubsub.close()
            except Exception as e:
                logger.error(f"{self.name} Error closing pubsub: {e}")
            try:
                relay.close()
            except Exception as e:
                logger.error(f"{self.name} Error closing relay: {e}")

    def start(self):
        self.thread = threading.Thread(target=self._runloop, daemon=True)
        self.thread.start()

    def stop(self):
        self._stop.set()
        if self.thread:
            self.thread.join(timeout=2)
