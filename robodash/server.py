import importlib
from pathlib import Path
from flask import Flask, send_from_directory
from flask_socketio import SocketIO
from loguru import logger

DIST_DIR = Path(__file__).parent / "dist"

from robodash.config import settings
from robodash.utils import iter_leaf_paths


class RoboDashServer:
    def __init__(self):
        """
        Initialize the API server and register configured endpoints.

        :returns: None.
        """
        self.app = Flask(__name__, static_folder=str(DIST_DIR), static_url_path="")
        self.socketio = SocketIO(
            self.app,
            cors_allowed_origins="*",
            path=settings.socketio_path(),
        )
        self._register_routes()
        self._register_dashboard()

    def start(self, host="0.0.0.0", debug=False):
        """
        Start the Flask development server.

        :param host: Host interface to bind to.
        :param debug: Whether to enable debug mode.
        :returns: None.
        """
        logger.info(
            "Starting robodash server on {}:{} (debug={})",
            host,
            settings.data.get("port"),
            debug,
        )
        self.socketio.run(
            self.app,
            host=host,
            port=settings.data.get("port"),
            debug=debug,
        )

    def _register_routes(self):
        """
        Register all API endpoints defined in the configuration.

        :returns: None.
        """
        endpoints = settings.data.get("endpoints", {})
        route_count = 0
        socket_count = 0
        for key_path, definition in iter_leaf_paths(endpoints):
            route_path = settings.relative_url("endpoints", *key_path)
            endpoint_name = "robodash." + ".".join(key_path)
            handler_path = definition["handler"]
            module_path, attr = handler_path.rsplit(".", 1)
            module = importlib.import_module(module_path)
            handler = getattr(module, attr)
            methods = definition["methods"]
            sock_methods = [method for method in methods if method == "SOCK"]
            http_methods = [method for method in methods if method != "SOCK"]
            if sock_methods:
                self._register_socket_route(route_path, endpoint_name, handler)
                socket_count += 1
            if http_methods:
                self.app.add_url_rule(
                    route_path,
                    endpoint=endpoint_name,
                    view_func=handler,
                    methods=http_methods,
                )
                route_count += 1
        logger.info(
            "Registered {} robodash routes ({} socket namespaces)",
            route_count,
            socket_count,
        )

    def _register_socket_route(self, namespace, endpoint_name, handler):
        """
        Register a Socket.IO namespace for a stream endpoint.

        :param namespace: Namespace path to bind.
        :param endpoint_name: Endpoint identifier for logging.
        :param handler: Stream handler instance.
        :returns: None.
        """
        handler.attach_socketio(self.socketio, namespace)

        def _on_connect(_ns=namespace):
            logger.info("Socket connected: {}", _ns)

        def _on_disconnect(reason=None, _ns=namespace):
            logger.info("Socket disconnected: {} (reason: {})", _ns, reason)

        def _on_send(payload, _handler=handler):
            _handler.ingest(payload)
            return {"status": "received"}

        self.socketio.on_event("connect", _on_connect, namespace=namespace)
        self.socketio.on_event("disconnect", _on_disconnect, namespace=namespace)
        self.socketio.on_event("send", _on_send, namespace=namespace)

    def _register_dashboard(self):
        """
        Register the dashboard route to serve the React frontend.

        :returns: None.
        """
        @self.app.route("/")
        def serve_dashboard():
            return send_from_directory(self.app.static_folder, "index.html")
