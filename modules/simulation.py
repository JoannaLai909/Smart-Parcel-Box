
"""
Simulation Module
Owner: Joanna

Simulates parcel detection and camera capture
without Raspberry Pi hardware.
"""

import config
from datetime import datetime

_present = False
_new_delivery = False
_initialized = False


def initialize():
    """Initialize the simulated sensor."""

    global _present, _new_delivery, _initialized

    _present = False
    _new_delivery = False
    _initialized = True

    print("[Simulation] Initialized")


def simulate_delivery():
    """Simulate a parcel being placed inside the box."""

    global _present, _new_delivery

    if not _initialized:
        raise RuntimeError("Simulation is not initialized.")

    if _present:
        print("[Sensor] Box already occupied")
        return False

    _present = True
    _new_delivery = True

    print("[Sensor] Parcel detected")

    return True


def simulate_pickup():
    """Simulate removing the parcel."""

    global _present, _new_delivery

    if not _initialized:
        raise RuntimeError("Simulation is not initialized.")

    if not _present:
        return False

    _present = False
    _new_delivery = False

    print("[Sensor] Parcel removed")

    return True


def detect_delivery():
    """Return True once for each delivery event."""

    global _new_delivery

    if _new_delivery:
        _new_delivery = False
        return True

    return False


def is_parcel_present():
    """Return whether the box contains a parcel."""

    return _present


def get_sensor_state():
    """Return the current sensor state."""

    if not _initialized:
        return "UNKNOWN"

    return "OCCUPIED" if _present else "EMPTY"


def take_photo():
    """Generate a simulated parcel photo."""

    config.PHOTO_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    photo_path = (
        config.PHOTO_DIR /
        f"simulated_{timestamp}.svg"
    )

    svg = """
    <svg xmlns="http://www.w3.org/2000/svg"
         width="600" height="400"
         viewBox="0 0 600 400">

        <rect width="600" height="400"
              fill="#e8edf2"/>

        <polygon points="180,140 300,80 420,140 300,200"
                 fill="#e5ba82" stroke="#9c7041"/>

        <polygon points="180,140 300,200 300,320 180,260"
                 fill="#b98650" stroke="#9c7041"/>

        <polygon points="300,200 420,140 420,260 300,320"
                 fill="#ce9e66" stroke="#9c7041"/>

        <text x="300" y="360" text-anchor="middle"
              font-family="Arial" font-size="20"
              fill="#334155">
            Simulated Parcel Photo
        </text>

    </svg>
    """

    photo_path.write_text(svg, encoding="utf-8")

    print(f"[Camera] Photo saved: {photo_path}")

    return str(photo_path)


def cleanup():
    """Reset simulation resources."""

    global _present, _new_delivery, _initialized

    _present = False
    _new_delivery = False
    _initialized = False

    print("[Simulation] Cleaned up")