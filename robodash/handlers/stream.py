class Stream:
    _channels = set()

    def __init__(self, channel):
        """
        Initialize the stream handler for a channel.

        :param channel: Stream channel identifier.
        :returns: None.
        """
        if channel in self._channels:
            raise ValueError(f"Stream channel '{channel}' already exists")
        self._channels.add(channel)
        self._latest = None
        self._socketio = None
        self._socket_namespace = None

    def attach_socketio(self, socketio, namespace):
        """
        Attach a Socket.IO broadcaster to this stream.

        :param socketio: SocketIO instance to emit events from.
        :param namespace: Namespace to broadcast stream updates on.
        :returns: None.
        """
        self._socketio = socketio
        self._socket_namespace = namespace

    def ingest(self, payload):
        """
        Ingest a payload and broadcast it to websocket listeners.

        :param payload: Raw payload data to broadcast.
        :returns: None.
        """
        self._latest = payload
        if self._socketio is None or self._socket_namespace is None:
            return
        self._socketio.emit("stream", payload, namespace=self._socket_namespace)

__all__ = ["Stream"]