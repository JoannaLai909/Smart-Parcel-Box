
import time
from gpiozero import DistanceSensor

TRIGGER_PIN = 5
ECHO_PIN = 6

DETECT_CM = 15.0
CLEAR_CM = 20.0
STABLE_READINGS = 3

_sensor = None
_present = None
_candidate = None
_count = 0
_new_delivery = False
_last_distance = None
_last_poll = 0.0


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
    """更新距離與包裹狀態。"""
    global _present, _candidate, _count
    global _new_delivery, _last_distance, _last_poll

    now = time.monotonic()

    if now - _last_poll < 0.15:
        return _last_distance

    _last_poll = now
    _last_distance = _get_sensor().distance * 100

    if _last_distance <= DETECT_CM:
        observed = True
    elif _last_distance >= CLEAR_CM:
        observed = False
    else:
        observed = _present

    if observed is None:
        return _last_distance

    if observed == _candidate:
        _count += 1
    else:
        _candidate = observed
        _count = 1

    if _count >= STABLE_READINGS and observed != _present:
        # 第一次讀取只建立初始狀態
        if _present is False and observed is True:
            _new_delivery = True

        _present = observed

    return _last_distance


def is_parcel_present():
    """回傳目前是否有包裹。"""
    update_sensor()
    return _present is True


def detect_delivery():
    """新包裹放入時只回傳一次 True。"""
    global _new_delivery

    update_sensor()

    if _new_delivery:
        _new_delivery = False
        return True

    return False


def close_sensor():
    """關閉感測器並釋放 GPIO。"""
    global _sensor

    if _sensor is not None:
        _sensor.close()
        _sensor = None
