from loguru import logger

from .send_log import send_log


def setup_web_logging():
    def _should_send(record):
        name = record["name"]
        return not name.startswith("robodash")

    def _sink(message):
        send_log(str(message).rstrip("\n"))

    logger.add(_sink, filter=_should_send)
