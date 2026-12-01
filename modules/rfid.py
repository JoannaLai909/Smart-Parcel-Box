from collections import deque

# 模擬授權卡片 UID（非實際卡片資料）
AUTHORIZED_UIDS = {
    "123456789",
    "987654321"
}

# 模擬等待讀取的卡片
_pending_cards = deque()


def simulate_card(uid):
    """模擬使用者刷卡。"""
    _pending_cards.append(str(uid).strip())


def read_card():
    """讀取卡片 UID，沒有卡片時回傳 None。"""
    if not _pending_cards:
        return None

    uid = _pending_cards.popleft()
    print(f"[RFID] Card UID: {uid}")
    return uid


def verify_card(uid):
    """驗證卡片是否具有取件權限。"""
    if uid is None:
        return False

    uid = str(uid).strip()

    if uid in AUTHORIZED_UIDS:
        print("[RFID] Access granted")
        return True

    print("[RFID] Access denied")
    return False
