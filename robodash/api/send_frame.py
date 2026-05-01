from .socket_client import send_socket

try:
    import cv2
except Exception:
    cv2 = None


def send_frame(frame, namespace):
    """
    Encode a frame as JPEG and send it to a target URL.

    :param frame: OpenCV image frame to encode.
    :param namespace: Socket.IO namespace to emit to.
    :returns: None.
    """
    if cv2 is None:
        return

    success, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if not success:
        return

    send_socket(jpg.tobytes(), namespace)
