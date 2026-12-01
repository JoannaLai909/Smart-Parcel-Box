
"""
RFID Module
Owner: Shammy
功能：RFID 卡片讀取與身分驗證
"""

from collections import deque
import config


# Simulation data only
AUTHORIZED_UIDS = {
    "123456789",
    "987654321"
}

_initialized = False
_pending_cards = deque()


def initialize():
    """初始化 RFID 讀卡模組。"""
    global _initialized

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "RFID hardware is not configured."
        )

    _pending_cards.clear()
    _initialized = True

    print("[RFID] Initialized (Simulation)")


def simulate_card(uid):
    """模擬使用者刷卡，僅供測試使用。"""
    if not config.SIMULATION_MODE:
        raise RuntimeError("Simulation mode is disabled.")

    if not _initialized:
        raise RuntimeError("RFID is not initialized.")

    if uid is not None:
        _pending_cards.append(str(uid).strip())


def read_card():
    """讀取卡片 UID，沒有卡片時回傳 None。"""
    if not _initialized:
        raise RuntimeError("RFID is not initialized.")

    if config.SIMULATION_MODE:
        if not _pending_cards:
            return None

        uid = _pending_cards.popleft()

        print(f"[RFID] Card detected: {uid}")
        return uid

    raise NotImplementedError("RFID hardware is not configured.")


def verify_card(uid):
    """確認卡片是否具有取件權限。"""
    if uid is None:
        return False

    if not config.SIMULATION_MODE:
        raise NotImplementedError(
            "Real authorized cards are not configured."
        )

    authorized = str(uid).strip() in AUTHORIZED_UIDS

    if authorized:
        print("[RFID] Access granted")
    else:
        print("[RFID] Access denied")

    return authorized


def cleanup():
    """釋放 RFID 模組資源。"""
    global _initialized

    _pending_cards.clear()
    _initialized = False

    print("[RFID] Cleaned up")
