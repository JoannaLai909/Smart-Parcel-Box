"""
Servo Module
功能：控制取件門上鎖與解鎖
採用定時正反轉控制，支援模擬及硬體模式
"""

from time import sleep
import config


LOCK_ANGLE = 0
UNLOCK_ANGLE = 90

MIN_PULSE_WIDTH = 0.001
MAX_PULSE_WIDTH = 0.002
FRAME_WIDTH = 0.02

MOVE_DELAY = 0.5
LOCK_SPEED = 1
UNLOCK_SPEED =-1

_initialized = False
_locked = None
_current_angle = None
_servo = None


def initialize():
    global _initialized, _servo
    global _locked, _current_angle

    if _initialized:
        return

    if not config.SIMULATION_MODE:
        from gpiozero import Servo

        _servo = Servo(
            config.SERVO_PIN,
            initial_value=None,
            min_pulse_width=MIN_PULSE_WIDTH,
            max_pulse_width=MAX_PULSE_WIDTH,
            frame_width=FRAME_WIDTH
        )

    _initialized = True

    # Assume the door is manually locked at startup.
    _locked = True
    _current_angle = LOCK_ANGLE

    mode = (
        "Simulation"
        if config.SIMULATION_MODE
        else "Hardware"
    )

    print(f"[Servo] Initialized ({mode})")


def _move_to(angle):
    global _current_angle

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    if not config.SIMULATION_MODE:
        if _servo is None:
            raise RuntimeError(
                "Servo hardware is unavailable."
            )

        speed = (
            LOCK_SPEED
            if angle == LOCK_ANGLE
            else UNLOCK_SPEED
        )

        try:
            _servo.value = speed
            sleep(MOVE_DELAY)

        finally:
            _servo.detach()

    _current_angle = angle


def lock():
    global _locked

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    if _locked is True:
        print("[Servo] Already locked")
        return

    _locked = None
    _move_to(LOCK_ANGLE)
    _locked = True

    print("[Servo] Lock command completed")


def unlock():
    global _locked

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    if _locked is False:
        print("[Servo] Already unlocked")
        return

    _locked = None
    _move_to(UNLOCK_ANGLE)
    _locked = False

    print("[Servo] Unlock command completed")


def is_locked():
    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    return _locked


def cleanup():
    global _initialized, _locked
    global _current_angle, _servo

    try:
        if _servo is not None:
            try:
                _servo.detach()
            finally:
                _servo.close()

    finally:
        _servo = None
        _initialized = False
        _locked = None
        _current_angle = None

    print("[Servo] Cleaned up")
