
"""
Door Sensor Module
功能：偵測取件門的開關狀態
支援模擬模式及實體硬體模式
"""

import config


_initialized = False
_door_closed = None
_door_sensor = None

# True：磁鐵靠近時，開關導通
# 實際測試後確認是否需要反轉
CLOSED_WHEN_PRESSED = True


def initialize():
    """初始化門位感測器。"""
    global _initialized, _door_closed, _door_sensor

    if _initialized:
        return

    if config.SIMULATION_MODE:
        _door_closed = True
        print("[Door] Initialized (Simulation)")

    else:
        from gpiozero import Button

        _door_sensor = Button(
            config.DOOR_SENSOR_PIN,
            pull_up=True,
            bounce_time=0.05
        )

        _door_closed = None

        print(
            f"[Door] Initialized (Hardware), "
            f"GPIO={config.DOOR_SENSOR_PIN}"
        )

    _initialized = True


def is_door_closed():
    """確認取件門是否關閉。"""

    if not _initialized:
        raise RuntimeError(
            "Door sensor is not initialized."
        )

    if config.SIMULATION_MODE:
        return _door_closed

    if _door_sensor is None:
        raise RuntimeError(
            "Door sensor hardware is unavailable."
        )

    if CLOSED_WHEN_PRESSED:
        return bool(_door_sensor.is_pressed)

    return not _door_sensor.is_pressed


def simulate_door_open():
    """模擬使用者開門。"""
    global _door_closed

    if not config.SIMULATION_MODE:
        raise RuntimeError(
            "Simulation mode is disabled."
        )

    if not _initialized:
        raise RuntimeError(
            "Door sensor is not initialized."
        )

    _door_closed = False
    print("[Door] Opened")


def simulate_door_close():
    """模擬使用者關門。"""
    global _door_closed

    if not config.SIMULATION_MODE:
        raise RuntimeError(
            "Simulation mode is disabled."
        )

    if not _initialized:
        raise RuntimeError(
            "Door sensor is not initialized."
        )

    _door_closed = True
    print("[Door] Closed")


def cleanup():
    """釋放門位感測器資源。"""
    global _initialized, _door_closed, _door_sensor

    if _door_sensor is not None:
        _door_sensor.close()
        _door_sensor = None

    _initialized = False
    _door_closed = None

    print("[Door] Cleaned up")
