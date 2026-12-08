
"""
Servo Module
功能：控制取件門上鎖與解鎖
支援模擬模式及 MG996R 實體硬體模式
"""

from time import sleep
import config


# Servo configuration
LOCK_ANGLE = 0
UNLOCK_ANGLE = 90

MIN_PULSE_WIDTH = 0.001
MAX_PULSE_WIDTH = 0.002
FRAME_WIDTH = 0.02
MOVE_DELAY = 0.8

_initialized = False
_locked = None
_current_angle = None
_servo = None


def initialize():
    """初始化 Servo，預設為上鎖狀態。"""
    global _initialized, _servo

    if _initialized:
        return

    if not config.SIMULATION_MODE:
        from gpiozero import AngularServo

        _servo = AngularServo(
            config.SERVO_PIN,
            initial_angle=None,
            min_angle=0,
            max_angle=180,
            min_pulse_width=MIN_PULSE_WIDTH,
            max_pulse_width=MAX_PULSE_WIDTH,
            frame_width=FRAME_WIDTH
        )

    _initialized = True

    try:
        lock()
    except Exception:
        cleanup()
        raise

    mode = (
        "Simulation"
        if config.SIMULATION_MODE
        else "Hardware"
    )

    print(f"[Servo] Initialized ({mode})")


def _move_to(angle):
    """控制 Servo 移動至指定位置。"""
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

        _servo.angle = angle
        sleep(MOVE_DELAY)

    _current_angle = angle


def lock():
    """控制取件門上鎖。"""
    global _locked

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    _locked = None
    _move_to(LOCK_ANGLE)
    _locked = True

    print(
        f"[Servo] Locked, angle={_current_angle}"
    )


def unlock():
    """控制取件門解鎖。"""
    global _locked

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    _locked = None
    _move_to(UNLOCK_ANGLE)
    _locked = False

    print(
        f"[Servo] Unlocked, angle={_current_angle}"
    )


def is_locked():
    """取得最近一次成功下達的門鎖控制狀態。"""

    if not _initialized:
        raise RuntimeError(
            "Servo is not initialized."
        )

    return _locked


def cleanup():
    """釋放 Servo 模組資源。"""
    global _initialized, _locked
    global _current_angle, _servo

    try:
        if _servo is not None:
            _servo.close()
    finally:
        _servo = None
        _initialized = False
        _locked = None
        _current_angle = None

    print("[Servo] Cleaned up")
