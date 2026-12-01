
import time

from modules.sensor import (
    update_sensor,
    is_parcel_present,
    detect_delivery,
    close_sensor
)

try:
    print("Smart Parcel Box - Sensor Test")
    print("Press Ctrl+C to stop.")

    while True:
        distance = update_sensor()
        occupied = is_parcel_present()

        status = "OCCUPIED" if occupied else "EMPTY"

        print(
            f"Distance: {distance:.1f} cm | "
            f"Status: {status}"
        )

        if detect_delivery():
            print("NEW DELIVERY DETECTED!")

        time.sleep(0.3)

except KeyboardInterrupt:
    print("\nSensor test stopped.")

finally:
    close_sensor()
