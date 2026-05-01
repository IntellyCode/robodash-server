from robodash.config import settings

from .socket_client import send_socket


def send_gyro(x, y, z):
    """
    Send a gyro vector payload to the telemetry gyro endpoint.

    :param x: Gyro x-axis value.
    :param y: Gyro y-axis value.
    :param z: Gyro z-axis value.
    :returns: None.
    """
    namespace = settings.relative_url("telemetry", "gyro")
    send_socket({"gyro": {"x": x, "y": y, "z": z}}, namespace)


def send_operations(**operations):
    """
    Send operation statuses to the telemetry operations endpoint.

    :param operations: Operation name/status pairs.
    :returns: None.
    """
    namespace = settings.relative_url("telemetry", "operations")
    send_socket(operations, namespace)


def send_pi_state(fan_speed, temp, cpu_load, gpu_load):
    """
    Send Raspberry Pi state metrics to the telemetry pi state endpoint.

    :param fan_speed: Fan speed reading.
    :param temp: Temperature reading.
    :param cpu_load: CPU load reading.
    :param gpu_load: GPU load reading.
    :returns: None.
    """
    namespace = settings.relative_url("telemetry", "piState")
    send_socket(
        {
            "fanSpeed": fan_speed,
            "temp": temp,
            "cpuLoad": cpu_load,
            "gpuLoad": gpu_load,
        },
        namespace,
    )


def send_motor_status(**status):
    """
    Send motor statuses to the telemetry motor status endpoint.

    :param status: Motor name/status pairs.
    :returns: None.
    """
    namespace = settings.relative_url("telemetry", "motorStatus")
    send_socket(status, namespace)


def send_vision_data(human_x, human_y, human_z, guide_x, guide_y, guide_z):
    """
    Send vision tracking data to the telemetry vision data endpoint.

    :param human_x: Human target x coordinate.
    :param human_y: Human target y coordinate.
    :param human_z: Human target z coordinate.
    :param guide_x: Guide target x coordinate.
    :param guide_y: Guide target y coordinate.
    :param guide_z: Guide target z coordinate.
    :returns: None.
    """
    namespace = settings.relative_url("telemetry", "visionData")
    send_socket(
        {
            "human": {"x": human_x, "y": human_y, "z": human_z},
            "guide": {"x": guide_x, "y": guide_y, "z": guide_z},
        },
        namespace,
    )
