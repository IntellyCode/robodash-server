from robodash.config import settings
from .send_frame import send_frame


def send_processed_frame(frame):
    """
    Send a processed frame to the vision processed stream endpoint.

    :param frame: OpenCV image frame to encode and send.
    :returns: None.
    """
    namespace = settings.relative_url("vision", "processed")
    send_frame(frame, namespace)
