from robodash.config import settings

from .socket_client import send_socket


def send_thought(thought):
    """
    Send a thoughts payload to the thoughts stream endpoint.

    :param thought: JSON-serializable thoughts data.
    :returns: None.
    """
    namespace = settings.relative_url("thoughts", "stream")
    send_socket({"thought": thought}, namespace)
