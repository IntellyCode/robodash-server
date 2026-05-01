import os
import subprocess
from flask import jsonify, request
from loguru import logger
from pathlib import Path

from robodash.config import settings

ENT_DIR = Path("entrypoints")
VENV_DIR = settings.data.get("venv_dir")
VENV_PYTHON = (
    Path(VENV_DIR, "Scripts", "python.exe")
    if os.name == "nt"
    else Path(VENV_DIR, "bin", "python")
)

process = (None, False, None)
_process = None

def status():
    logger.info("Entry points status requested")
    return jsonify({"status": "Running"})


def start():
    global process
    global _process

    payload = request.get_json(silent=True) or {}
    entrypoint = payload.get("entrypoint")
    if entrypoint is None:
        logger.warning("Entry point start failed: missing 'entrypoints'")
        return jsonify({"status": "error", "error": "missing 'entrypoints'"}), 400

    entry_path = ENT_DIR / entrypoint
    if not entry_path.is_file():
        logger.warning("Entry point not found: {}", entrypoint)
        return jsonify({"status": "error", "error": "entrypoint not found"}), 404

    _process = subprocess.Popen([str(VENV_PYTHON), str(entry_path)])
    process = (entrypoint, True, _process.pid)

    logger.success("Entry point started: {} (pid={})", entrypoint, process[2])
    return jsonify({"status": "ok", "entrypoint": entrypoint, "pid": process[2]})


def stop():
    global process
    global _process

    if _process is None:
        process = (process[0], False, None)
        logger.info("Stop requested but no process was running")
        return jsonify({"status": "ok", "action": "stop"})

    try:
        _process.terminate()
        _process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        logger.warning("Stop timeout for pid={}", process[2])
        return jsonify({"status": "error", "error": "stop timeout"}), 504
    except OSError:
        logger.warning("Stop requested but process already exited (pid={})", process[2])
        pass

    process = (process[0], False, None)
    _process = None
    logger.success("Stopped entry point: {}", process[0])
    return jsonify({"status": "ok", "action": "stop"})


def force_stop():
    global process
    global _process

    if _process is None:
        process = (process[0], False, None)
        logger.info("Force stop requested but no process was running")
        return jsonify({"status": "ok", "action": "force_stop"})

    try:
        _process.kill()
        _process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        logger.warning("Force stop timeout for pid={}", process[2])
        return jsonify({"status": "error", "error": "force stop timeout"}), 504
    except OSError:
        logger.warning(
            "Force stop requested but process already exited (pid={})",
            process[2],
        )
        pass

    process = (process[0], False, None)
    _process = None
    logger.success("Force stopped entry point: {}", process[0])
    return jsonify({"status": "ok", "action": "force_stop"})

def available():
    if not ENT_DIR.exists():
        logger.warning("Entry points directory missing: {}", ENT_DIR)
        return jsonify([])
    files = []
    for entry in ENT_DIR.iterdir():
        if entry.is_file() and entry.suffix == ".py":
            files.append(f"{entry.name}")
    files.sort()
    logger.info("Entry points available: {}", files)
    return files
