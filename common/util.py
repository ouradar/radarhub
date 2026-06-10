import os
import re
import hashlib

from .cosmetics import colored_variables


def get_redis_host_port(settings) -> tuple:
    """
    Get the Redis host and port from Django settings.
    :param settings: Django settings object.
    :return: Tuple of (host, port).
    """
    if hasattr(settings, "CHANNEL_LAYERS") and isinstance(settings.CHANNEL_LAYERS, dict):
        hosts = settings.CHANNEL_LAYERS.get("default", {}).get("CONFIG", {}).get("hosts", [])
        if hosts:
            source = hosts[0]
        else:
            raise ValueError("No Redis host found in CHANNEL_LAYERS configuration.")
    if isinstance(source, tuple) or isinstance(source, list):
        host, port = source[0], source[1]
        port = int(port)
    elif isinstance(source, dict):
        host = source.get("address", "localhost")
        if isinstance(host, str) and "redis://" in host:
            # string could be "redis://redis:6379/0", extract host and port
            host = host.replace("redis://", "").split("/")[0]
            parts = host.split(":")
            host = parts[0]
            port = int(parts[1]) if len(parts) > 1 else 6379
        else:
            port = int(source.get("port", 6379))
    elif isinstance(source, str) and "redis://" in source:
        # string could be "redis://redis:6379/0", extract host and port
        source = source.replace("redis://", "").split("/")[0]
        parts = source.split(":")
        host = parts[0]
        port = int(parts[1]) if len(parts) > 1 else 6379
    else:
        host = source
        port = 6379
    return host, port


def load_env_var(var_name: str, default: str) -> str:
    """
    Canonical "Docker" way of supporting secrets via secret files and environment variables.
    Check for "VAR_NAME" + "_FILE" and if present load contents of the file as the secret.
    Otherwise, check for "VAR_NAME" env variable or load default value.
    Default values for sensitive variables will likely result in a crash in production.
    """
    var_file_name = f"{var_name}_FILE"
    env_var = os.getenv(var_file_name, "")
    if env_var != "":
        with open(env_var, "r") as var_file:
            return var_file.read().rstrip()
    return os.getenv(var_name, default)


# !!!BEWARE!!! bool("False") evaluates to true because a non-empty string is a truthy value!
# See, https://docs.python.org/3/library/stdtypes.html#truth
def str_to_bool_permissive(value: str) -> bool:
    if value.lower() in ["false", "f", "0", ""] or value == None:
        return False
    return True


def hash_files(files: list) -> str:
    """
    Hash the contents of a list of files and return the last 8 characters of the SHA256 hash.
    :param files: List of file paths.
    :return: Last 8 characters of the SHA256 hash of the file contents.
    """
    if not files:
        return "00000000"
    if not isinstance(files, list):
        raise TypeError("files must be a list")
    content = "".join(open(file).read() for file in sorted(files)).encode()
    return hashlib.sha256(content).hexdigest()[-8:]


def get_webpack_entries(file: str) -> list:
    """
    Get the webpack entries from the given file.
    :param file: Path to the webpack config file.
    :return: List of webpack entries.
    """
    if os.path.exists(file):
        text = " ".join([line.strip() for line in open(file).readlines()])
        return re.findall(r"(?<=\s)[a-z]*(?=:\s\{\simport)", text)
    return ["index"]


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def show_settings(settings, func=print):
    show = (
        f"{colored_variables(settings.VERBOSE)}\n"
        f"{colored_variables(settings.DEBUG)}\n"
        f"{colored_variables(settings.SIMULATE)}\n"
        f"{colored_variables(settings.BASE_DIR)}\n"
        f"{colored_variables(settings.CONFIG_DIR)}\n"
        f"{colored_variables(settings.FRONTEND_DIR)}\n"
        f"{colored_variables(settings.LOG_DIR)}\n"
        f"{colored_variables(settings.CODE_HASH)}\n"
        f"{colored_variables(settings.CSS_HASH)}\n"
        f"{colored_variables(settings.VERSION)}\n"
        f"{colored_variables(settings.ENTRIES)}\n"
        f"{colored_variables(settings.CHANNEL_LAYERS)}\n"
    )
    func(show)
