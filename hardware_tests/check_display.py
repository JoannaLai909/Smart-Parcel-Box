
"""
Display Hardware Test
Owner: Shammy
功能：測試實體 LCD 與 LED 狀態顯示
"""

import config
from modules import display


def main():

    config.SIMULATION_MODE = False

    statuses = {
        "1": config.STATUS_EMPTY,
        "2": config.STATUS_PARCEL_ARRIVED,
        "3": config.STATUS_ACCESS_GRANTED,
        "4": config.STATUS_ACCESS_DENIED,
        "5": config.STATUS_DOOR_UNLOCKED,
        "6": config.STATUS_DOOR_OPEN,
        "7": config.STATUS_PARCEL_PICKED_UP,
        "8": config.STATUS_ERROR
    }

    try:

        display.initialize()

        print("===== Display Hardware Test =====")

        while True:

            print("\n1. Empty")
            print("2. Parcel Arrived")
            print("3. Access Granted")
            print("4. Access Denied")
            print("5. Door Unlocked")
            print("6. Door Open")
            print("7. Parcel Picked Up")
            print("8. System Error")
            print("0. Exit")

            choice = input("Select an option: ").strip()

            if choice == "0":

                break

            elif choice in statuses:

                display.show_status(statuses[choice])

                print(
                    f"Status: {display.get_status()}"
                )

                print(
                    f"LED: {display.get_led_status()}"
                )

            else:

                print("Invalid option")

    except KeyboardInterrupt:

        print("\n[Test] Stopped")

    finally:

        display.cleanup()


if __name__ == "__main__":
    main()
