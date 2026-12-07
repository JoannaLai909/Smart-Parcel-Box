
"""
Smart Parcel Box - Main Controller
Owner: Joanna

Features:
- Non-blocking event loop
- Parcel delivery and photo capture
- RFID access control
- Automatic door locking
- Unlock timeout
- SQLite event history
- Delivery data recovery
- Node-RED dashboard integration
"""

import time
import threading
import queue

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

        self.unlock_deadline = None

        self.last_dashboard_state = None
        self.last_dashboard_update = 0

        self.dashboard_dirty = True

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

        self.restore_delivery_data()

        self.running = True

        self.restore_parcel_status()

        print("[System] Smart Parcel Box Ready")

        self.update_dashboard(force=True)

    # ==============================
    # Data recovery
    # ==============================

    def restore_delivery_data(self):

        latest = database.get_latest_delivery()

        if latest:

            self.delivery_time = latest["timestamp"]
            self.latest_photo = latest["photo_path"]

            print("[System] Delivery data restored")

        else:

            print("[System] No previous delivery")

    # ==============================
    # System status
    # ==============================

    def set_status(self, status):

        if self.status != status:

            self.status = status
            display.show_status(status)

            print(f"[System] Status: {status}")

            self.dashboard_dirty = True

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
    # Database event recording
    # ==============================

    def record_event(self, event_type, photo_path=None):

        event_id = database.save_event(
            event_type,
            photo_path
        )

        self.dashboard_dirty = True

        return event_id

    # ==============================
    # Delivery process
    # ==============================

    def handle_delivery(self):

        print("\n===== DELIVERY EVENT =====")

        self.latest_photo = None

        try:

            self.latest_photo = simulation.take_photo()

        except Exception as error:

            print(f"[Camera] Error: {error}")

            self.record_event(
                config.EVENT_ERROR
            )

        self.record_event(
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

        if self.pickup_session:

            print("[System] Pickup already in progress")

            return False

        print("\n===== RFID VERIFICATION =====")

        if not rfid.verify_card(uid):

            self.record_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_ACCESS_DENIED
            )

            return False

        self.record_event(
            config.EVENT_ACCESS_GRANTED
        )

        if not simulation.is_parcel_present():

            print("[System] No parcel available")

            self.restore_parcel_status()

            return False

        if not door.is_door_closed():

            self.set_status(
                config.STATUS_ERROR
            )

            self.record_event(
                config.EVENT_ERROR
            )

            return False

        self.parcel_before_pickup = True

        servo.unlock()

        self.pickup_session = True
        self.door_opened = False

        self.unlock_deadline = (
            time.monotonic()
            + config.UNLOCK_TIMEOUT
        )

        self.set_status(
            config.STATUS_DOOR_UNLOCKED
        )

        print(
            f"[System] Open door within "
            f"{config.UNLOCK_TIMEOUT} seconds"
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

                self.unlock_deadline = None

                self.set_status(
                    config.STATUS_DOOR_OPEN
                )

        elif self.door_opened:

            self.finish_pickup()

    # ==============================
    # Auto-lock timeout
    # ==============================

    def check_unlock_timeout(self):

        if not self.pickup_session:
            return

        if self.unlock_deadline is None:
            return

        if time.monotonic() < self.unlock_deadline:
            return

        if not door.is_door_closed():
            return

        print("\n[System] Unlock timeout")

        self.cancel_pickup()

    def cancel_pickup(self):

        if not self.pickup_session:
            return False

        if not door.is_door_closed():

            print("[System] Close the door first")

            return False

        servo.lock()

        self.reset_pickup_session()

        self.restore_parcel_status()

        print("[System] Pickup cancelled")

        self.dashboard_dirty = True

        return True

    def reset_pickup_session(self):

        self.pickup_session = False
        self.door_opened = False
        self.parcel_before_pickup = False

        self.unlock_deadline = None

    # ==============================
    # Finish pickup
    # ==============================

    def finish_pickup(self):

        if not door.is_door_closed():
            return

        servo.lock()

        if (
            self.parcel_before_pickup
            and not simulation.is_parcel_present()
        ):

            self.record_event(
                config.EVENT_PICKUP
            )

            self.set_status(
                config.STATUS_PARCEL_PICKED_UP
            )

            print("[System] Parcel pickup completed")

        else:

            print("[System] Parcel remains inside")

        self.reset_pickup_session()

        self.restore_parcel_status()

        self.dashboard_dirty = True

    # ==============================
    # Event processing
    # ==============================

    def process_events(self):

        self.monitor_door()

        self.check_unlock_timeout()

        if simulation.detect_delivery():

            self.handle_delivery()

        uid = rfid.read_card()

        if uid is not None:

            self.handle_card(uid)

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
    # Dashboard update
    # ==============================

    def update_dashboard(self, force=False):

        state = self.get_system_state()

        now = time.monotonic()

        changed = (
            state != self.last_dashboard_state
            or self.dashboard_dirty
        )

        # Retry or refresh every 5 seconds
        periodic_update = (
            now - self.last_dashboard_update >= 5
        )

        if not (
            force or changed or periodic_update
        ):
            return

        if (
            not force
            and now - self.last_dashboard_update < 0.5
        ):
            return

        self.last_dashboard_update = now

        success = dashboard.update_dashboard(state)

        if success:

            self.last_dashboard_state = state
            self.dashboard_dirty = False

    # ==============================
    # Simulation commands
    # ==============================

    def handle_command(self, choice):

        if choice == "1":

            if not self.pickup_session:

                simulation.simulate_delivery()

            else:

                print("[System] Pickup in progress")

        elif choice == "2":

            rfid.simulate_card("123456789")

        elif choice == "3":

            rfid.simulate_card("000000000")

        elif choice == "4":

            if (
                self.pickup_session
                and not servo.is_locked()
            ):

                door.simulate_door_open()

            else:

                print("[System] Door is locked")

        elif choice == "5":

            if (
                self.pickup_session
                and not door.is_door_closed()
                and not servo.is_locked()
            ):

                simulation.simulate_pickup()

            else:

                print("[System] Open the door first")

        elif choice == "6":

            door.simulate_door_close()

        elif choice == "7":

            self.show_system_state()

        elif choice == "8":

            self.show_history()

        elif choice == "9":

            self.cancel_pickup()

        elif choice == "h":

            show_menu()

        elif choice == "0":

            self.running = False

        else:

            print("Invalid option")

    # ==============================
    # Cleanup
    # ==============================

    def cleanup(self):

        self.running = False

        if door.is_door_closed():

            servo.lock()

        else:

            print("[Warning] Door remains open")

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
h. Show Menu
0. Exit

================================
""")


# ==================================
# Input thread
# ==================================

def input_worker(command_queue):

    while True:

        try:

            choice = input(
                "Select an option: "
            ).strip()

            command_queue.put(choice)

            if choice == "0":
                return

        except EOFError:

            command_queue.put("0")

            return


# ==================================
# Main event loop
# ==================================

def main():

    controller = ParcelBoxController()

    controller.initialize()

    command_queue = queue.Queue()

    show_menu()

    thread = threading.Thread(
        target=input_worker,
        args=(command_queue,),
        daemon=True
    )

    thread.start()

    try:

        while controller.running:

            controller.process_events()

            try:

                choice = command_queue.get_nowait()

                controller.handle_command(choice)

            except queue.Empty:

                pass

            if not controller.running:
                break

            controller.process_events()

            controller.update_dashboard()

            time.sleep(config.POLL_INTERVAL)

    except KeyboardInterrupt:

        print("\n[System] Interrupted")

    finally:

        controller.cleanup()


if __name__ == "__main__":

    main()
