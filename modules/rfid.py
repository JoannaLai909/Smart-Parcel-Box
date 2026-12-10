
"""
RFID Module
功能：RFID 卡片讀取與身分驗證
支援模擬模式及 RC522 實體硬體模式
"""

import os
from collections import deque
import config


# Simulation data only
AUTHORIZED_UIDS = {
    "123456789",
    "987654321"
}
ROLE_DELIVERY = "DELIVERY"
ROLE_PICKUP = "PICKUP"
ROLE_UNKNOWN = "UNKNOWN"

_initialized = False
_pending_cards = deque()
_reader = None


def get_hardware_authorized_uids():
    """從本機環境變數取得真實授權卡片。"""

    return {
        uid.strip().upper()
        for uid in os.environ.get(
            "PARCEL_AUTHORIZED_UIDS", ""
        ).split(",")
        if uid.strip()
    }


def initialize():
    """初始化 RFID 讀卡模組。"""
    global _initialized, _reader

    if _initialized:
        return

    _pending_cards.clear()

    if config.SIMULATION_MODE:
        print("[RFID] Initialized (Simulation)")

    else:
        from pirc522 import RFID

        _reader = RFID(
            bus=0,
            device=0,
            pin_rst=22,
            pin_irq=None
        )

        print("[RFID] Initialized (Hardware)")

    _initialized = True


def simulate_card(uid):
    """模擬使用者刷卡，僅供測試使用。"""

    if not config.SIMULATION_MODE:
        raise RuntimeError(
            "Simulation mode is disabled."
        )

    if not _initialized:
        raise RuntimeError(
            "RFID is not initialized."
        )

    if uid is not None:
        _pending_cards.append(
            str(uid).strip()
        )


def read_card():
    """讀取卡片 UID，沒有卡片時回傳 None。"""

    if not _initialized:
        raise RuntimeError(
            "RFID is not initialized."
        )

    if config.SIMULATION_MODE:

        if not _pending_cards:
            return None

        uid = _pending_cards.popleft()

        print(f"[RFID] Card detected: {uid}")

        return uid

    if _reader is None:
        raise RuntimeError(
            "RFID hardware is unavailable."
        )

    # 進行一次卡片偵測，不等待使用者刷卡
    error, _ = _reader.request()

    if error:
        return None

    error, uid_bytes = _reader.anticoll()

    if error or not uid_bytes:
        return None

    # 此版本先支援常見的 4-byte UID 卡片
    if len(uid_bytes) != 5:
        return None

    # 排除最後一個 BCC 檢查位元組
    uid = "".join(
        f"{value:02X}"
        for value in uid_bytes[:4]
    )

    print("[RFID] Card detected")

    return uid


def verify_card(uid):
    """確認卡片是否具有取件權限。"""

    if uid is None:
        return False

    if config.SIMULATION_MODE:
        authorized = (
            str(uid).strip()
            in AUTHORIZED_UIDS
        )

    else:
        authorized = (
            str(uid).strip().upper()
            in get_hardware_authorized_uids()
        )

    if authorized:
        print("[RFID] Access granted")

    else:
        print("[RFID] Access denied")

    return authorized


def get_card_role(uid):
    """Identify the role of an RFID card."""

    if uid is None:
        return ROLE_UNKNOWN

    uid = str(uid).strip().upper()

    if uid == config.DELIVERY_UID:
        return ROLE_DELIVERY

    if uid == config.PICKUP_UID:
        return ROLE_PICKUP

    return ROLE_UNKNOWN


def cleanup():
    """釋放 RFID 模組資源。"""
    global _initialized, _reader

    try:
        if _reader is not None:
            _reader.cleanup()

    finally:
        _reader = None
        _pending_cards.clear()
        _initialized = False

    print("[RFID] Cleaned up")
