from robodash.config import settings
from .send_frame import send_frame

try:
    import cv2
except Exception:
    cv2 = None

DEPTH_SCALE_ALPHA = 0.085


def send_depth_frame(frame):
    """
    Send a depth frame to the vision depth stream endpoint.

    :param frame: OpenCV image frame to encode and send.
    :returns: None.
    """
    if cv2 is None:
        return

    namespace = settings.relative_url("vision", "depth")
    depth_ui8 = cv2.convertScaleAbs(frame, alpha=DEPTH_SCALE_ALPHA)
    heatmap = cv2.applyColorMap(depth_ui8, cv2.COLORMAP_MAGMA)
    send_frame(heatmap, namespace)
