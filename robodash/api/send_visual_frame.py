from robodash.config import settings
from .send_frame import send_frame


def send_visual_frame(frame):
    """
    Send a visual frame to the thoughts visuals stream endpoint.

    :param frame: OpenCV image frame to encode and send.
    :returns: None.
    """
    namespace = settings.relative_url("thoughts", "visuals")
    send_frame(frame, namespace)
