
"""
LED Hardware Test
Owner: Shammy
功能：獨立測試紅色及綠色 LED
"""

import config


def main():

    from gpiozero import LED

    green = None
    red = None

    try:

        green = LED(
            config.LED_GREEN_PIN,
            initial_value=False
        )

        red = LED(
            config.LED_RED_PIN,
            initial_value=False
        )

        print("===== LED Hardware Test =====")

        while True:

            print("\n1. Green LED")
            print("2. Red LED")
            print("3. Both LEDs")
            print("4. Turn off all LEDs")
            print("0. Exit")

            choice = input("Select an option: ").strip()

            if choice == "1":

                green.on()
                red.off()
                print("[LED] GREEN")

            elif choice == "2":

                green.off()
                red.on()
                print("[LED] RED")

            elif choice == "3":

                green.on()
                red.on()
                print("[LED] BOTH")

            elif choice == "4":

                green.off()
                red.off()
                print("[LED] OFF")

            elif choice == "0":

                break

            else:

                print("Invalid option")

    except KeyboardInterrupt:

        print("\n[Test] Stopped")

    finally:

        if green is not None:
            green.off()
            green.close()

        if red is not None:
            red.off()
            red.close()

        print("[LED] Cleaned up")


if __name__ == "__main__":
    main()
