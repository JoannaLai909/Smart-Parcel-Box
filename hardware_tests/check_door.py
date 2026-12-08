
"""
Door Hardware Test
Owner: Shammy
功能：測試實體門磁感測器
"""

import time
import config
from modules import door


def main():

    config.SIMULATION_MODE = False

    try:
        door.initialize()

        print("===== Door Hardware Test =====")
        print("Move the magnet near and away.")
        print("Press Ctrl+C to stop.")

        last_state = None

        while True:

            closed = door.is_door_closed()

            if closed != last_state:

                if closed:
                    print("[Door] CLOSED")
                else:
                    print("[Door] OPEN")

                last_state = closed

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n[Test] Stopped")

    finally:
        door.cleanup()


if __name__ == "__main__":
    main()
