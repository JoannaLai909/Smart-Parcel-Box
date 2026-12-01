
import json
import time
from datetime import datetime
from pathlib import Path

from modules.sensor import (
    update_sensor,
    is_parcel_present,
    detect_delivery,
    close_sensor
)
from modules.camera import take_photo


PROJECT_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = PROJECT_DIR / "data" / "delivery_test_events.jsonl"


def save_test_event(timestamp, photo_path):
    """將測試收件事件寫入本地紀錄。"""

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    event = {
        "event": "parcel_delivered",
        "timestamp": timestamp,
        "photo_path": photo_path
    }

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event, ensure_ascii=False) + "\n")


def main():
    print("Smart Parcel Box - Delivery Test")
    print("Waiting for parcel...")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            distance = update_sensor()
            occupied = is_parcel_present()

            status = "OCCUPIED" if occupied else "EMPTY"

            print(
                f"Distance: {distance:.1f} cm | "
                f"Status: {status}"
            )

            if detect_delivery():
                print("\nNEW DELIVERY DETECTED!")

                timestamp = datetime.now().astimezone().isoformat(
                    timespec="seconds"
                )

                try:
                    photo_path = take_photo()
                except Exception as error:
                    print(f"Camera failed: {error}")
                else:
                    save_test_event(timestamp, photo_path)

                    print("Parcel received!")
                    print(f"Time: {timestamp}")
                    print(f"Photo: {photo_path}")
                    print("Event saved.\n")

            time.sleep(0.3)

    except KeyboardInterrupt:
        print("\nTest stopped.")

    finally:
        close_sensor()


if __name__ == "__main__":
    main()
