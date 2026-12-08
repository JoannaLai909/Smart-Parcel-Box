
"""
RFID Hardware Test
Owner: Shammy
功能：測試 RC522 實體讀卡與身分驗證
"""

import time
import config
from modules import rfid


def main():

    config.SIMULATION_MODE = False

    try:

        rfid.initialize()

        print("===== RFID Hardware Test =====")
        print("Place a card near the RFID reader.")
        print("Press Ctrl+C to stop.")

        last_uid = None
        last_seen = 0.0

        if not rfid.get_hardware_authorized_uids():
            print("[Warning] No authorized cards configured.")

        while True:

            uid = rfid.read_card()
            now = time.monotonic()

            if uid is not None:

                if uid != last_uid or now - last_seen > 1.0:

                    print(f"\n[RFID] UID: {uid}")

                    if rfid.verify_card(uid):

                        print("[Test] ACCESS GRANTED")

                    else:

                        print("[Test] ACCESS DENIED")

                    print("Remove the card before scanning again.")

                last_uid = uid
                last_seen = now

            time.sleep(0.2)

    except KeyboardInterrupt:

        print("\n[Test] Stopped")

    finally:

        rfid.cleanup()


if __name__ == "__main__":
    main()
