
"""
Smart Parcel Box - Main Controller
Owner: Joanna

Simulation version:
- Parcel delivery
- Automatic photo capture
- RFID verification
- Door lock control
- Parcel pickup
- Event history
"""

import config

from modules import database
from modules import simulation
from modules import rfid
from modules import servo
from modules import door
from modules import display
from modules import dashboard


class ParcelBoxController:

    def __init__(self):

        self.running = False
        self.status = config.STATUS_EMPTY

        self.latest_photo = None
        self.delivery_time = None

        self.pickup_session = False
        self.door_opened = False
        self.parcel_before_pickup = False

    # ==============================
    # System initialization
    # ==============================

    def initialize(self):

        if not config.SIMULATION_MODE:
            raise NotImplementedError(
                "Hardware integration is not ready."
            )

        database.initialize()

        simulation.initialize()
        rfid.initialize()
        door.initialize()
        servo.initialize()
        display.initialize()

        self.running = True

        self.set_status(config.STATUS_EMPTY)

        print("[System] Smart Parcel Box Ready")
        dashboard.update_dashboard(
            self.get_system_state()
        )

    # ==============================
    # System status
    # ==============================

    def set_status(self, status):

        self.status = status

        display.show_status(status)

        print(f"[System] Status: {status}")

    def restore_parcel_status(self):

        if simulation.is_parcel_present():
            self.set_status(
                config.STATUS_PARCEL_ARRIVED
            )
        else:
            self.set_status(
                config.STATUS_EMPTY
            )

    # ==============================
    # Delivery process
    # ==============================

    def handle_delivery(self):

        print("\n===== DELIVERY EVENT =====")

        self.latest_photo = None

        try:
            self.latest_photo = (
                simulation.take_photo()
            )

        except Exception as error:

            print(f"[Camera] Error: {error}")

            database.save_event(
                config.EVENT_ERROR
            )

        database.save_event(
            config.EVENT_DELIVERY,
            self.latest_photo
        )

        latest = database.get_latest_delivery()

        if latest:
            self.delivery_time = latest["timestamp"]

        self.set_status(
            config.STATUS_PARCEL_ARRIVED
        )

    # ==============================
    # RFID verification
    # ==============================

    def handle_card(self, uid):

        print("\n===== RFID VERIFICATION =====")

        if self.pickup_session:
            print("[System] Pickup already in progress")
            return False

        if not rfid.verify_card(uid):

            database.save_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_ACCESS_DENIED
            )

            print("[System] Unauthorized card")

            return False

        database.save_event(
            config.EVENT_ACCESS_GRANTED
        )

        self.set_status(
            config.STATUS_ACCESS_GRANTED
        )

        if not simulation.is_parcel_present():

            print("[System] No parcel available")

            self.restore_parcel_status()

            return False

        if not door.is_door_closed():

            self.set_status(config.STATUS_ERROR)

            database.save_event(
                config.EVENT_ERROR
            )

            return False

        self.parcel_before_pickup = (
            simulation.is_parcel_present()
        )

        servo.unlock()

        self.pickup_session = True
        self.door_opened = False

        self.set_status(
            config.STATUS_DOOR_UNLOCKED
        )

        return True

    # ==============================
    # Door monitoring
    # ==============================

    def monitor_door(self):

        if not self.pickup_session:
            return

        if not door.is_door_closed():

            if not self.door_opened:

                self.door_opened = True

                self.set_status(
                    config.STATUS_DOOR_OPEN
                )

        elif self.door_opened:

            self.finish_pickup()

    # ==============================
    # Pickup process
    # ==============================

    def finish_pickup(self):

        if not door.is_door_closed():
            return

        print("\n===== PICKUP COMPLETED =====")

        servo.lock()

        parcel_present = (
            simulation.is_parcel_present()
        )

        if (
            self.parcel_before_pickup
            and not parcel_present
        ):

            database.save_event(
                config.EVENT_PICKUP
            )

            self.set_status(
                config.STATUS_PARCEL_PICKED_UP
            )

        elif parcel_present:

            print("[System] Parcel remains inside")

        self.pickup_session = False
        self.door_opened = False
        self.parcel_before_pickup = False

        self.restore_parcel_status()

    # ==============================
    # Event processing
    # ==============================

    def process_events(self):

        if simulation.detect_delivery():

            self.handle_delivery()

        uid = rfid.read_card()

        if uid is not None:

            self.handle_card(uid)

        self.monitor_door()

    # ==============================
    # System information
    # ==============================

    def get_system_state(self):

        return {
            "status": self.status,

            "parcel_present":
                simulation.is_parcel_present(),

            "locked":
                servo.is_locked(),

            "door_closed":
                door.is_door_closed(),

            "delivery_time":
                self.delivery_time,

            "photo_path":
                self.latest_photo,

            "pickup_session":
                self.pickup_session
        }

    def show_system_state(self):

        print("\n===== SYSTEM STATE =====")

        for key, value in (
            self.get_system_state().items()
        ):
            print(f"{key}: {value}")

    def show_history(self):

        print("\n===== EVENT HISTORY =====")

        history = database.get_history()

        if not history:
            print("No events")
            return

        for event in history:
            print(event)

    # ==============================
    # System cleanup
    # ==============================

    def cleanup(self):

        self.running = False

        if door.is_door_closed():
            servo.lock()

        display.cleanup()
        servo.cleanup()
        door.cleanup()
        rfid.cleanup()
        simulation.cleanup()

        print("[System] Shutdown completed")


# ==================================
# Simulation menu
# ==================================

def show_menu():

    print("""
================================
       SMART PARCEL BOX
         Simulation Mode
================================

1. Simulate Delivery
2. Scan Authorized RFID Card
3. Scan Unauthorized RFID Card
4. Open Door
5. Remove Parcel
6. Close Door
7. Show System State
8. Show Event History
9. Cancel Pickup
0. Exit

================================
""")


def main():

    controller = ParcelBoxController()

    controller.initialize()

    try:

        while controller.running:

            show_menu()

            choice = input(
                "Select an option: "
            ).strip()

            if choice == "1":

                simulation.simulate_delivery()

            elif choice == "2":

                rfid.simulate_card("123456789")

            elif choice == "3":

                rfid.simulate_card("000000000")

            elif choice == "4":

                if (
                    controller.pickup_session
                    and not servo.is_locked()
                ):
                    door.simulate_door_open()

                else:
                    print("[System] Door is locked")

            elif choice == "5":

                if (
                    controller.pickup_session
                    and not door.is_door_closed()
                    and not servo.is_locked()
                ):
                    simulation.simulate_pickup()

                else:
                    print(
                        "[System] Open the door first"
                    )

            elif choice == "6":

                door.simulate_door_close()

            elif choice == "7":

                controller.show_system_state()

            elif choice == "8":

                controller.show_history()

            elif choice == "9":

                if (
                    controller.pickup_session
                    and door.is_door_closed()
                ):
                    servo.lock()

                    controller.pickup_session = False
                    controller.door_opened = False
                    controller.parcel_before_pickup = False

                    controller.restore_parcel_status()

                    print("[System] Pickup cancelled")

                else:
                    print(
                        "[System] Cannot cancel pickup"
                    )

            elif choice == "0":

                break

            else:

                print("Invalid option")

            controller.process_events()

            dashboard.update_dashboard(
                controller.get_system_state()
            )

    except KeyboardInterrupt:

        print("\n[System] Interrupted")

    finally:

        controller.cleanup()


if __name__ == "__main__":
    main()
