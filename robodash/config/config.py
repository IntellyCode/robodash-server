from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Literal

from loguru import logger
from pydantic import BaseModel, ConfigDict, Field, RootModel, ValidationError, field_validator
from pydantic.types import StringConstraints
from requests import Session

from robodash.utils import iter_leaf_paths


NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
AllowedMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD", "SOCK"]


class EndpointSchema(BaseModel):
    """Schema for one endpoint leaf entry."""

    path: NonEmptyString
    methods: list[AllowedMethod]
    handler: NonEmptyString

    @field_validator("handler", mode="after")
    @classmethod
    def normalize_handler(cls, value: str) -> str:
        """Normalize endpoint handler path to full module path."""
        if value.startswith("robodash."):
            return value
        return f"robodash.{value}"


class EndpointTreeSchema(RootModel):
    """Recursive endpoint tree."""

    root: dict[str, EndpointSchema | EndpointTreeSchema]


class RobodashConfigSchema(BaseModel):
    """Top-level schema for robodash config.json."""

    serverUrl: NonEmptyString
    port: int = Field(ge=1, le=65535)
    apiBaseUrl: NonEmptyString
    venv_dir: NonEmptyString
    endpoints: EndpointTreeSchema

    model_config = ConfigDict(extra="forbid")

    @field_validator("apiBaseUrl", mode="after")
    @classmethod
    def normalize_api_base_url(cls, value: str) -> str:
        """Normalize API base URL to a single leading slash."""
        return f"/{value.strip('/')}"


class Config:
    """Load and validate robodash JSON configuration."""

    def __init__(self, path: str = "robodash/config/config.json"):
        """Load and validate the robodash configuration.

        :param path: Path to config JSON file.
        :returns: None.
        """
        self.path = Path(path)
        self.data = self._load()
        self._socket_namespaces = None
        self._validate()

        self.session = Session()
        self.session.headers.update({"User-Agent": "robodash/1.0"})

        logger.success(f"Config loaded from file {self.path}")

    def socket_namespaces(self):
        """Return Socket.IO namespaces for SOCK endpoints.

        :returns: List of Socket.IO namespaces.
        """
        if self._socket_namespaces is not None:
            return self._socket_namespaces

        namespaces = []
        endpoints = self.data.get("endpoints", {})
        for key_path, definition in iter_leaf_paths(endpoints):
            methods = definition.get("methods", [])
            if "SOCK" in methods:
                namespaces.append(self.relative_url("endpoints", *key_path))
        self._socket_namespaces = tuple(namespaces)
        return list(self._socket_namespaces)

    def socketio_path(self):
        """Return the Socket.IO handshake path under the API base URL.

        :returns: Socket.IO handshake path.
        """
        api = self.data.get("apiBaseUrl", "").strip("/")
        if api:
            return f"/{api}/socket.io"
        return "/socket.io"

    def _load(self) -> dict:
        with self.path.open(encoding="utf-8") as file:
            return json.load(file)

    def _validate(self):
        """Validate and normalize the full robodash configuration.

        :returns: None.
        :raises ValueError: If the configuration is invalid.
        """
        schema = RobodashConfigSchema.model_validate(self.data)
        self.data = schema.model_dump()

    def get(self, *keys):
        """Retrieve an endpoint path by walking the config tree.

        :param keys: Path of keys in config data.
        :returns: Endpoint path value.
        :raises KeyError: If the path does not exist.
        """
        node = self.data
        for key in [*keys, "path"]:
            if not isinstance(node, dict) or key not in node:
                raise KeyError(f"The keys {keys} don't form a complete sequence")
            node = node[key]
        return node

    def url(self, *keys) -> str:
        """Build a full HTTP URL for an endpoint.

        :param keys: Endpoint key path.
        :returns: Full HTTP URL.
        :raises KeyError: If endpoint path is missing.
        """
        base = self.data["serverUrl"].rstrip("/")
        port = str(self.data.get("port", "")).strip()
        if port:
            base = f"{base}:{port}"
        if not keys:
            api = self.data.get("apiBaseUrl", "").strip("/")
            return f"http://{base}/{api}"
        path = self.relative_url(*keys).lstrip("/")
        return f"http://{base}/{path}"

    def relative_url(self, *keys) -> str:
        """Build an API-relative URL for an endpoint.

        :param keys: Endpoint key path.
        :returns: URL starting with apiBaseUrl.
        :raises KeyError: If endpoint path is missing.
        """
        try:
            endpoint = self.get(*keys)
        except KeyError:
            endpoint = self.get("endpoints", *keys)
        api = self.data.get("apiBaseUrl").strip("/")
        path = endpoint.lstrip("/")
        return f"/{api}/{path}"


settings = Config()
