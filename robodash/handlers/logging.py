from pathlib import Path
from flask import jsonify, request, send_file
from loguru import logger

from .stream import Stream

LOGS_DIR = Path("logs")


def directory():
    if not LOGS_DIR.exists():
        return jsonify([])

    files = []
    for entry in LOGS_DIR.iterdir():
        if entry.is_file() and entry.suffix == ".log":
            files.append(f"/logs/{entry.name}")
    files.sort()
    logger.info("Logs available: {}", files)
    return files


def read():
    payload = request.get_json(silent=True) or {}
    file = payload.get("file")
    if not file:
        logger.warning("File parameter not provided")
        return jsonify({"status": "error", "error": "missing 'file'"}), 400
    candidate = LOGS_DIR / file
    if not candidate.is_file():
        logger.warning(f"File {file} missing")
        return jsonify({"status": "error", "error": "file not found"}), 404

    return send_file(candidate.resolve(),  mimetype="text/plain; charset=utf-8")

stream = Stream("logging.stream")
