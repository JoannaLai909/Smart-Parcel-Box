
import time

from modules.sensor import (
    update_sensor,
    detect_delivery,
    get_sensor_state,
    close_sensor
)

try:
    print("Smart Parcel Box - Sensor Reliability Test")
    print("Press Ctrl+C to stop.\n")

    while True:
        distance = update_sensor()
        status = get_sensor_state()

        print(
            f"Distance: {distance:.1f} cm | "
            f"Status: {status}"
        )

        if detect_delivery():
            print("NEW DELIVERY DETECTED!")

        time.sleep(0.3)

except KeyboardInterrupt:
    print("\nTest stopped.")

finally:
    close_sensor()
