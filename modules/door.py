
"""
Door Sensor Module
Owner: Shammy
功能：偵測取件門的開關狀態
"""

import config


_initialized = False
_door_closed = None


def initialize():
    """初始化門位感測器。"""
    global _initialized, _door_closed

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Door sensor hardware is not configured."
        )

    _initialized = True
    _door_closed = True

    print("[Door] Initialized (Simulation)")


def is_door_closed():
    """確認取件門是否關閉。"""
    if not _initialized:
        raise RuntimeError("Door sensor is not initialized.")

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Door sensor hardware is not configured."
        )

    return _door_closed


def simulate_door_open():
    """模擬使用者開門。"""
    global _door_closed

    if not config.SIMULATION_MODE:
        raise RuntimeError("Simulation mode is disabled.")

    if not _initialized:
        raise RuntimeError("Door sensor is not initialized.")

    _door_closed = False

    print("[Door] Opened")


def simulate_door_close():
    """模擬使用者關門。"""
    global _door_closed

    if not config.SIMULATION_MODE:
        raise RuntimeError("Simulation mode is disabled.")

    if not _initialized:
        raise RuntimeError("Door sensor is not initialized.")

    _door_closed = True

    print("[Door] Closed")


def cleanup():
    """釋放門位感測器資源。"""
    global _initialized, _door_closed

    _initialized = False
    _door_closed = None

    print("[Door] Cleaned up")
