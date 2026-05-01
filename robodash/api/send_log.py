from robodash.config import settings

from .socket_client import send_socket


def send_log(entry):
    """
    Send a log entry to the logging stream endpoint.

    :param entry: Log message string.
    :returns: None.
    """
    namespace = settings.relative_url("logging", "stream")
    send_socket({"log": entry}, namespace)
