
import time
import math
from gpiozero import DistanceSensor

# GPIO settings
TRIGGER_PIN = 5
ECHO_PIN = 6

# Temporary thresholds (calibrate after box arrives)
DETECT_CM = 15.0
CLEAR_CM = 20.0

MIN_VALID_CM = 3.0
MAX_VALID_CM = 95.0

STABLE_READINGS = 3
SAMPLE_INTERVAL = 0.25

_sensor = None

_present = None
_candidate = None
_count = 0

_new_delivery = False
_last_distance = None
_last_poll = 0.0
_invalid_streak = 0


def _get_sensor():
    global _sensor

    if _sensor is None:
        _sensor = DistanceSensor(
            echo=ECHO_PIN,
            trigger=TRIGGER_PIN,
            max_distance=1.0
        )

    return _sensor


def update_sensor():
    """Read distance and update parcel state."""
    global _present, _candidate, _count
    global _new_delivery, _last_distance
    global _last_poll, _invalid_streak

    now = time.monotonic()

    if now - _last_poll < SAMPLE_INTERVAL:
        return _last_distance

    _last_poll = now

    try:
        distance = _get_sensor().distance * 100
    except (OSError, RuntimeError, ValueError):
        distance = None

    # Invalid or out-of-range reading
    if (
        distance is None
        or not math.isfinite(distance)
        or distance < MIN_VALID_CM
        or distance >= MAX_VALID_CM
    ):
        _invalid_streak += 1
        _candidate = None
        _count = 0
        _last_distance = 100.0

        # Do not change parcel state
        return _last_distance

    _invalid_streak = 0
    _last_distance = distance

    # Hysteresis to prevent unstable switching
    if distance <= DETECT_CM:
        observed = True

    elif distance >= CLEAR_CM:
        observed = False

    else:
        _candidate = None
        _count = 0
        return distance

    # Count consecutive readings
    if observed == _candidate:
        _count += 1
    else:
        _candidate = observed
        _count = 1

    if _count >= STABLE_READINGS and observed != _present:

        # A new delivery requires confirmed EMPTY -> OCCUPIED
        if _present is False and observed is True:
            _new_delivery = True

        _present = observed

    return distance


def is_parcel_present():
    """Return the last confirmed parcel presence state."""
    update_sensor()
    return _present is True


def detect_delivery():
    """Return True once for each new delivery event."""
    global _new_delivery

    update_sensor()

    if _new_delivery:
        _new_delivery = False
        return True

    return False


def get_sensor_state():
    """Return a readable sensor state."""
    update_sensor()

    if _invalid_streak >= 3:
        return "SENSOR_ERROR"

    if _present is None:
        return "UNKNOWN"

    return "OCCUPIED" if _present else "EMPTY"


def close_sensor():
    """Release GPIO resources."""
    global _sensor

    if _sensor is not None:
        _sensor.close()
        _sensor = None
