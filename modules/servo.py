
"""
Servo Module
Owner: Shammy
功能：控制取件門上鎖與解鎖
"""

import config


# Simulation angles
LOCK_ANGLE = 0
UNLOCK_ANGLE = 90

_initialized = False
_locked = None
_current_angle = None


def initialize():
    """初始化 Servo，預設為上鎖狀態。"""
    global _initialized

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Servo hardware is not configured."
        )

    _initialized = True
    lock()

    print("[Servo] Initialized (Simulation)")


def lock():
    """控制取件門上鎖。"""
    global _locked, _current_angle

    if not _initialized:
        raise RuntimeError("Servo is not initialized.")

    if not config.SIMULATION_MODE:
        raise NotImplementedError("Servo hardware is not configured.")

    _locked = True
    _current_angle = LOCK_ANGLE

    print(f"[Servo] Locked, angle={_current_angle}")


def unlock():
    """控制取件門解鎖。"""
    global _locked, _current_angle

    if not _initialized:
        raise RuntimeError("Servo is not initialized.")

    if not config.SIMULATION_MODE:
        raise NotImplementedError("Servo hardware is not configured.")

    _locked = False
    _current_angle = UNLOCK_ANGLE

    print(f"[Servo] Unlocked, angle={_current_angle}")


def is_locked():
    """取得模擬門鎖狀態，供測試使用。"""
    if not _initialized:
        raise RuntimeError("Servo is not initialized.")

    return _locked


def cleanup():
    """釋放 Servo 模組資源。"""
    global _initialized, _locked, _current_angle

    _initialized = False
    _locked = None
    _current_angle = None

    print("[Servo] Cleaned up")
