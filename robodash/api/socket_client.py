import socketio
from socketio.exceptions import ConnectionError as SocketIOConnectionError, BadNamespaceError
from loguru import logger

from robodash.config import settings

_client = None
_client_attempted = False


def get_client():
    """
    Get or create the socket client connection.

    :returns: Connected socketio.Client instance.
    """
    global _client, _client_attempted

    if _client is not None:
        return _client
    if _client_attempted:
        return None
    _client_attempted = True
    client = socketio.Client()
    try:
        client.connect(
            settings.url(),
            namespaces=settings.socket_namespaces(),
            socketio_path=settings.socketio_path(),
            wait_timeout=1,
        )
        logger.info("Socket client connected successfully")
        _client = client
    except Exception:
        logger.debug("Dashboard not reachable, socket sends will be skipped")
        _client = None
        return None


def send_socket(payload, namespace):
    """
    Send data through the socket connection.

    :param payload: Data to send.
    :param namespace: Socket namespace to use.
    :returns: None.
    """
    try:
        client = get_client()
        if client is None:
            return
        client.emit("send", payload, namespace=namespace)
    except (SocketIOConnectionError, BadNamespaceError):
        return
    except Exception as exc:
        logger.error(f"Failed to send socket message: {exc}")
