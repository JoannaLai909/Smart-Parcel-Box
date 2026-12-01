
"""
Display Module
Owner: Shammy
功能：LCD 文字顯示及 LED 狀態控制
"""

import config


STATUS_MAP = {
    config.STATUS_EMPTY: (
        "Box Empty",
        "System Ready",
        "OFF"
    ),
    config.STATUS_PARCEL_ARRIVED: (
        "Parcel Arrived",
        "Scan your card",
        "GREEN"
    ),
    config.STATUS_ACCESS_GRANTED: (
        "Access Granted",
        "Please wait",
        "GREEN"
    ),
    config.STATUS_ACCESS_DENIED: (
        "Access Denied",
        "Try again",
        "RED"
    ),
    config.STATUS_DOOR_UNLOCKED: (
        "Door Unlocked",
        "Open the door",
        "GREEN"
    ),
    config.STATUS_DOOR_OPEN: (
        "Door Open",
        "Take your parcel",
        "GREEN"
    ),
    config.STATUS_PARCEL_PICKED_UP: (
        "Parcel Picked Up",
        "Thank you",
        "GREEN"
    ),
    config.STATUS_ERROR: (
        "System Error",
        "Check device",
        "RED"
    )
}

_initialized = False
_current_status = None
_current_led = None


def initialize():
    """初始化 LCD 與 LED。"""
    global _initialized

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Display hardware is not configured."
        )

    _initialized = True

    print("[Display] Initialized (Simulation)")

    show_status(config.STATUS_EMPTY)


def show_status(status):
    """根據共用系統狀態更新 LCD 與 LED。"""
    global _current_status, _current_led

    if not _initialized:
        raise RuntimeError("Display is not initialized.")

    if status not in STATUS_MAP:
        raise ValueError(f"Unknown status: {status}")

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Display hardware is not configured."
        )

    line1, line2, led = STATUS_MAP[status]

    _current_status = status
    _current_led = led

    print(f"[LCD] {line1}")
    print(f"[LCD] {line2}")
    print(f"[LED] {led}")


def get_status():
    """取得目前顯示狀態，供測試使用。"""
    return _current_status


def get_led_status():
    """取得目前 LED 狀態，供測試使用。"""
    return _current_led


def cleanup():
    """釋放 LCD 與 LED 資源。"""
    global _initialized, _current_status, _current_led

    _initialized = False
    _current_status = None
    _current_led = "OFF"

    print("[Display] Cleaned up")
