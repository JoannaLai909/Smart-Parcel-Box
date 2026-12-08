
"""
Servo Hardware Test
Owner: Shammy
功能：測試 MG996R 實體馬達的上鎖及解鎖
"""

import config
from modules import servo


def main():

    config.SIMULATION_MODE = False

    print("===== Servo Hardware Test =====")
    print("Remove the mechanical load before testing.")

    if input("Ready to start? (y/n): ").strip().lower() != "y":
        return

    try:
        servo.initialize()

        while True:

            print("\n1. Lock")
            print("2. Unlock")
            print("3. Check lock state")
            print("0. Exit")

            choice = input("Select an option: ").strip()

            if choice == "1":

                servo.lock()

            elif choice == "2":

                servo.unlock()

            elif choice == "3":

                print(
                    f"[Servo] Commanded lock state: "
                    f"{servo.is_locked()}"
                )

            elif choice == "0":

                break

            else:

                print("Invalid option")

    except KeyboardInterrupt:

        print("\n[Test] Stopped")

    finally:

        servo.cleanup()


if __name__ == "__main__":
    main()
