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
        self.relay = redis.StrictRedis(host=self.host, port=self.port, db=0)
        self.pubsub = self.relay.pubsub()
        self.channel = "sse-relay"

    def _runloop(self):
        logger.info(f"{self.name} Started   {colored_variables(self.host, self.port)}")
        self.pubsub.subscribe(self.channel)
        for message in self.pubsub.listen():
            if message["type"] != "message":
                continue
            data = json.loads(message["data"])
            items = data.get("items", [])
            logger.debug(f"{self.name} {colored_variables(items)}")
            pathway = data.pop("pathway")
            send_event("sse", pathway, data)

    def start(self):
        self.thread = threading.Thread(target=self._runloop)
        self.thread.daemon = True
        self.thread.start()
