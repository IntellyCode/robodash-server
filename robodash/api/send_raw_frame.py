from robodash.config import settings
from .send_frame import send_frame


def send_raw_frame(frame):
    """
    Send a raw camera frame to the vision raw stream endpoint.

    :param frame: OpenCV image frame to encode and send.
    :returns: None.
    """
    namespace = settings.relative_url("vision", "raw")
    send_frame(frame, namespace)
