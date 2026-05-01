from robodash.config import settings
from .send_frame import send_frame


def send_histogram_frame(frame):
    """
    Send a histogram frame to the vision histogram stream endpoint.

    :param frame: OpenCV image frame to encode and send.
    :returns: None.
    """
    namespace = settings.relative_url("vision", "histogram")
    send_frame(frame, namespace)
