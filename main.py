
"""
Smart Parcel Box - Main Controller
Owner: Joanna

Features:
- Simulation and Raspberry Pi hardware modes
- Hardware abstraction layer
- Asynchronous camera capture
- Asynchronous dashboard communication
- RFID access control
- Automatic door locking
- Unlock timeout
- Sensor fault handling
- Delayed pickup confirmation
- SQLite event history
- Delivery data recovery
"""

import time
import threading
import queue

import config

from modules import database
from modules import dashboard
from modules.hardware import Hardware
from modules.camera_worker import CameraWorker


class ParcelBoxController:

    def __init__(self):

        self.hardware = Hardware()

        self.rfid_mode = (
            getattr(
                config,
                "PARCEL_DETECTION_MODE",
                "ULTRASONIC"
            ) == "RFID"
        )

        self.last_card_uid = None
        self.last_card_seen = 0.0
        self.card_release_interval = 1.0

        self.dashboard_worker = (
            dashboard.DashboardWorker()
        )

        self.camera_worker = CameraWorker(
            self.hardware.take_photo
        )

        self.running = False
        self.status = config.STATUS_EMPTY

        self.latest_photo = None
        self.delivery_time = None
        self.latest_delivery_id = None

        self.camera_busy = False
        self.pending_camera_event_id = None

        self.delivery_session = False
        self.pickup_session = False
        self.door_opened = False
        self.unexpected_door_open = False
        self.parcel_before_pickup = False

        self.unlock_deadline = None

        self.last_dashboard_state = None
        self.last_dashboard_update = 0
        self.dashboard_dirty = True

        self.sensor_fault = False
        self.last_sensor_state = None
        self.last_confirmed_presence = None

        self.pending_pickup_check = False
        self.pickup_check_deadline = None

    # ==============================
    # System initialization
    # ==============================

    def initialize(self):

        database.initialize()

        self.hardware.initialize()

        try:

            self.restore_delivery_data()

            self.running = True

            self.restore_parcel_status()

            if self.rfid_mode:
                self.hardware.show_status(self.status)

            self.dashboard_worker.start()

            if not config.SIMULATION_MODE:

                self.camera_worker.start()

            print("[System] Smart Parcel Box Ready")

            self.update_dashboard(force=True)

        except Exception:

            self.running = False
            raise

    # ==============================
    # Data recovery
    # ==============================

    def restore_delivery_data(self):

        latest = database.get_latest_delivery()

        if latest:

            self.latest_delivery_id = latest["id"]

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

            self.hardware.show_status(status)

            print(f"[System] Status: {status}")

            self.dashboard_dirty = True

    def restore_parcel_status(self):

        sensor_state = self.hardware.get_sensor_state()

        if sensor_state == "OCCUPIED":

            self.set_status(
                config.STATUS_PARCEL_ARRIVED
            )

        elif sensor_state == "EMPTY":

            self.set_status(
                config.STATUS_EMPTY
            )

        else:

            self.set_status(
                config.STATUS_ERROR
            )

    # ==============================
    # Sensor monitoring
    # ==============================

    def monitor_sensor(self):

        sensor_state = self.hardware.get_sensor_state()

        if sensor_state not in ("EMPTY", "OCCUPIED"):

            if sensor_state != self.last_sensor_state:

                if sensor_state != "UNKNOWN":

                    self.record_event(
                        config.EVENT_ERROR
                    )

            self.last_sensor_state = sensor_state

            if not self.sensor_fault:

                self.sensor_fault = True

                self.set_status(
                    config.STATUS_ERROR
                )

                print(f"[Sensor] {sensor_state}")

            return False

        self.last_sensor_state = sensor_state

        self.last_confirmed_presence = (
            sensor_state == "OCCUPIED"
        )

        if self.sensor_fault:

            self.sensor_fault = False

            print("[Sensor] Recovered")

            if self.pickup_session:

                if self.hardware.is_door_closed():

                    self.set_status(
                        config.STATUS_DOOR_UNLOCKED
                    )

                else:

                    self.set_status(
                        config.STATUS_DOOR_OPEN
                    )

            else:

                self.restore_parcel_status()

            self.dashboard_dirty = True

        return True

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

        # Record delivery immediately.

        event_id = self.record_event(
            config.EVENT_DELIVERY
        )

        self.latest_delivery_id = event_id

        latest = database.get_latest_delivery()

        if latest:

            self.delivery_time = latest["timestamp"]

        self.set_status(
            config.STATUS_PARCEL_ARRIVED
        )

        # Simulation mode:
        # Preserve compatibility with existing tests.

        if config.SIMULATION_MODE:

            try:

                photo_path = self.hardware.take_photo()

                if not photo_path:

                    raise RuntimeError(
                        "Camera returned no photo"
                    )

                if not database.update_event_photo(
                    event_id,
                    photo_path
                ):

                    raise RuntimeError(
                        "Failed to update delivery photo"
                    )

                self.latest_photo = str(photo_path)

            except Exception as error:

                print(f"[Camera] Error: {error}")

                self.record_event(
                    config.EVENT_ERROR
                )

        # Hardware mode:
        # Submit capture task to camera worker.

        else:

            self.camera_busy = True

            self.pending_camera_event_id = event_id

            submitted = self.camera_worker.submit(
                event_id
            )

            if submitted:

                print("[Camera] Capture requested")

            else:

                self.camera_busy = False

                self.pending_camera_event_id = None

                self.record_event(
                    config.EVENT_ERROR
                )

                print("[Camera] Failed to submit capture")

        self.dashboard_dirty = True

    # ==============================
    # Camera result processing
    # ==============================

    def process_camera_results(self):

        if config.SIMULATION_MODE:
            return

        while True:

            result = self.camera_worker.get_result()

            if result is None:
                break

            event_id = result["event_id"]

            if event_id == self.pending_camera_event_id:

                self.camera_busy = False

                self.pending_camera_event_id = None

            if result["success"] and result["photo_path"]:

                photo_path = result["photo_path"]

                updated = database.update_event_photo(
                    event_id,
                    photo_path
                )

                if updated:

                    if event_id == self.latest_delivery_id:

                        self.latest_photo = str(photo_path)

                    print("[Camera] Capture completed")

                else:

                    self.record_event(
                        config.EVENT_ERROR
                    )

                    print("[Camera] Photo update failed")

            else:

                print(
                    f"[Camera] Capture failed: "
                    f"{result['error']}"
                )

                self.record_event(
                    config.EVENT_ERROR
                )

            self.dashboard_dirty = True

    # ==============================
    # RFID verification
    # ==============================

    def handle_rfid_access(self, uid):

        if (
            self.delivery_session
            or self.pickup_session
            or self.pending_pickup_check
        ):
            print("[System] Another operation is active")
            return False

        role = self.hardware.get_card_role(uid)

        if role not in ("DELIVERY", "PICKUP"):

            self.record_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_ACCESS_DENIED
            )

            return False

        if self.camera_busy:
            print("[System] Camera busy, scan again shortly")
            return False

        if (
            self.unexpected_door_open
            or not self.hardware.is_door_closed()
            or self.hardware.is_locked() is not True
        ):
            print("[System] Door is not secured")
            return False

        occupied = self.hardware.is_parcel_present()

        if role == "DELIVERY" and occupied:

            self.record_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_BOX_OCCUPIED
            )

            print("[System] Box already occupied")
            return False

        if role == "PICKUP" and not occupied:

            self.record_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_NO_PARCEL
            )

            print("[System] No parcel available")
            return False

        self.record_event(
            config.EVENT_ACCESS_GRANTED
        )

        self.hardware.unlock()

        self.delivery_session = role == "DELIVERY"
        self.pickup_session = role == "PICKUP"

        self.parcel_before_pickup = occupied
        self.door_opened = False

        self.unlock_deadline = (
            time.monotonic() + config.UNLOCK_TIMEOUT
        )

        self.set_status(
            config.STATUS_DOOR_UNLOCKED
        )

        print(f"[RFID] {role} card accepted")
        print("[System] Open door within 15 seconds")

        return True


    def handle_card(self, uid):

        if self.unexpected_door_open:
            print("[System] Close the door first")
            return False

        if self.rfid_mode:

            return self.handle_rfid_access(uid)


        if self.pickup_session:

            print("[System] Pickup already in progress")

            return False

        if self.pending_pickup_check:

            print("[System] Checking previous pickup")

            return False

        if self.hardware.get_sensor_state() not in (
            "EMPTY", "OCCUPIED"
        ):

            print("[System] Sensor not ready")

            return False

        print("\n===== RFID VERIFICATION =====")

        if self.rfid_mode:

            authorized = (
                self.hardware.get_card_role(uid)
                == "PICKUP"
            )

        else:

            authorized = self.hardware.verify_card(uid)

        if not authorized:

            self.record_event(
                config.EVENT_ACCESS_DENIED
            )

            self.set_status(
                config.STATUS_ACCESS_DENIED
            )

            return False

        if self.camera_busy:

            print("[System] Camera is capturing")

            print("[System] Please scan again shortly")

            return False

        self.record_event(
            config.EVENT_ACCESS_GRANTED
        )

        if self.hardware.get_sensor_state() != "OCCUPIED":

            print("[System] No parcel available")

            self.restore_parcel_status()

            return False

        if not self.hardware.is_door_closed():

            self.set_status(
                config.STATUS_ERROR
            )

            self.record_event(
                config.EVENT_ERROR
            )

            return False

        self.parcel_before_pickup = True

        self.hardware.unlock()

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

        door_closed = self.hardware.is_door_closed()

        # Unexpected door opening
        # outside an authorized pickup session.

        if not (self.pickup_session or self.delivery_session):

            if not door_closed:

                if not self.unexpected_door_open:

                    self.unexpected_door_open = True

                    self.set_status(
                        config.STATUS_ERROR
                    )

                    self.record_event(
                        config.EVENT_ERROR
                    )

                    print(
                        "[Warning] Unexpected door opening"
                    )

                return

            if self.unexpected_door_open:

                self.hardware.lock()

                self.unexpected_door_open = False

                self.restore_parcel_status()

                self.dashboard_dirty = True

                print(
                    "[System] Door secured"
                )

            return

        # Normal authorized pickup process.

        if not door_closed:

            if not self.door_opened:

                self.door_opened = True

                self.unlock_deadline = None

                self.set_status(
                    config.STATUS_DELIVERY_OPEN
                    if self.delivery_session
                    else config.STATUS_DOOR_OPEN
                )

        elif self.door_opened:

            if self.delivery_session:
                self.finish_delivery()
            else:
                self.finish_pickup()

    # ==============================
    # Auto-lock timeout
    # ==============================

    def check_unlock_timeout(self):

        if not (self.pickup_session or self.delivery_session):
            return

        if self.unlock_deadline is None:
            return

        if time.monotonic() < self.unlock_deadline:
            return

        if not self.hardware.is_door_closed():
            return

        print("\n[System] Unlock timeout")

        self.cancel_pickup()

    def cancel_pickup(self):

        if not (self.pickup_session or self.delivery_session):
            return False

        if not self.hardware.is_door_closed():

            print("[System] Close the door first")

            return False

        self.hardware.lock()

        self.reset_pickup_session()

        self.restore_parcel_status()

        print("[System] Operation cancelled")

        self.dashboard_dirty = True

        return True

    def reset_pickup_session(self):

        self.delivery_session = False
        self.pickup_session = False

        self.door_opened = False

        self.parcel_before_pickup = False

        self.unlock_deadline = None

    # ==============================
    # Finish pickup
    # ==============================

    def finish_delivery(self):

        if (
            not self.delivery_session
            or not self.door_opened
            or not self.hardware.is_door_closed()
        ):
            return

        self.hardware.lock()

        self.reset_pickup_session()

        self.handle_delivery()

        print("[System] Delivery completed")

        self.dashboard_dirty = True


    def finish_pickup(self):

        if not self.hardware.is_door_closed():
            return

        self.hardware.lock()

        if self.rfid_mode:

            if self.parcel_before_pickup:

                self.record_event(
                    config.EVENT_PICKUP
                )

                self.set_status(
                    config.STATUS_PARCEL_PICKED_UP
                )

                print(
                    "[System] Pickup completed "
                    "(authorized door cycle)"
                )

            self.pending_pickup_check = False
            self.pickup_check_deadline = None

            self.reset_pickup_session()
            self.restore_parcel_status()

            self.dashboard_dirty = True

            return

        self.pending_pickup_check = (
            self.parcel_before_pickup
        )

        delay = (
            0.0
            if config.SIMULATION_MODE
            else 1.5
        )

        self.pickup_check_deadline = (
            time.monotonic() + delay
        )

        self.reset_pickup_session()

        self.dashboard_dirty = True

    # ==============================
    # Pickup confirmation
    # ==============================

    def confirm_pickup(self):

        if not self.pending_pickup_check:
            return

        if time.monotonic() < self.pickup_check_deadline:
            return

        sensor_state = self.hardware.get_sensor_state()

        self.pending_pickup_check = False

        self.pickup_check_deadline = None

        if sensor_state == "EMPTY":

            self.record_event(
                config.EVENT_PICKUP
            )

            self.set_status(
                config.STATUS_PARCEL_PICKED_UP
            )

            print("[System] Parcel pickup completed")

        elif sensor_state == "OCCUPIED":

            print("[System] Parcel remains inside")

        else:

            self.record_event(
                config.EVENT_ERROR
            )

            self.set_status(
                config.STATUS_ERROR
            )

            print("[System] Pickup could not be confirmed")

            self.dashboard_dirty = True

            return

        self.restore_parcel_status()

        self.dashboard_dirty = True

    # ==============================
    # Event processing
    # ==============================

    def process_events(self):

        # Door safety has priority.

        self.monitor_door()

        self.check_unlock_timeout()

        sensor_ready = self.monitor_sensor()

        self.confirm_pickup()

        self.process_camera_results()

        # Do not process normal delivery or access
        # while the pickup door is unexpectedly open.

        if self.unexpected_door_open:

            self.set_status(
                config.STATUS_ERROR
            )

            return

        if (
            sensor_ready
            and not self.pending_pickup_check
            and not self.pickup_session
            and not self.delivery_session
            and not self.camera_busy
        ):

            if self.hardware.detect_delivery():

                self.handle_delivery()

        uid = self.hardware.read_card()

        if not self.rfid_mode or config.SIMULATION_MODE:

            if uid is not None:
                self.handle_card(uid)

        else:

            now = time.monotonic()

            if uid is None:

                if (
                    now - self.last_card_seen
                    >= self.card_release_interval
                ):
                    self.last_card_uid = None

            else:

                uid = str(uid).strip().upper()

                new_scan = (
                    uid != self.last_card_uid
                    or now - self.last_card_seen
                    >= self.card_release_interval
                )

                self.last_card_seen = now
                self.last_card_uid = uid

                if new_scan:
                    self.handle_card(uid)

    # ==============================
    # System information
    # ==============================

    def get_system_state(self):

        sensor_state = self.hardware.get_sensor_state()

        if sensor_state in ("EMPTY", "OCCUPIED"):

            self.last_confirmed_presence = (
                sensor_state == "OCCUPIED"
            )

        return {

            "status":
                self.status,

            "parcel_detection_mode":
                "RFID" if self.rfid_mode else "ULTRASONIC",

            "parcel_state_source":
                "RFID_RECORD" if self.rfid_mode else "SENSOR",

            "sensor_state":
                sensor_state,

            "parcel_state_confirmed":
                not self.rfid_mode
                and sensor_state in ("EMPTY", "OCCUPIED"),

            "parcel_present":
                self.last_confirmed_presence is True,

            "locked":
                self.hardware.is_locked(),

            "door_closed":
                self.hardware.is_door_closed(),

            "delivery_time":
                self.delivery_time,

            "photo_path":
                self.latest_photo,

            "delivery_session":
                self.delivery_session,

            "pickup_session":
                self.pickup_session,

            "pending_pickup_check":
                self.pending_pickup_check,

            "camera_busy":
                self.camera_busy,

            "unexpected_door_open":
                self.unexpected_door_open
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

        success = self.dashboard_worker.submit(state)

        if success:

            self.last_dashboard_update = now

            self.last_dashboard_state = state

            self.dashboard_dirty = False

    # ==============================
    # Simulation commands
    # ==============================

    def handle_command(self, choice):

        if choice == "1":

            if (
                not self.pickup_session
                and not self.delivery_session
                and not self.pending_pickup_check
                and not self.camera_busy
            ):

                if self.rfid_mode:

                    self.hardware.simulate_card(
                        config.DELIVERY_UID
                    )

                else:

                    self.hardware.simulate_delivery()

            else:

                print("[System] System busy")

        elif choice == "2":

            if self.rfid_mode:

                self.hardware.simulate_card(
                    config.PICKUP_UID
                )

            else:

                self.hardware.simulate_card(
                    "123456789"
                )

        elif choice == "3":

            self.hardware.simulate_card("000000000")

        elif choice == "4":

            if (
                (self.pickup_session or self.delivery_session)
                and not self.hardware.is_locked()
            ):

                self.hardware.simulate_door_open()

            else:

                print("[System] Door is locked")

        elif choice == "5":

            if (
                (self.pickup_session or self.delivery_session)
                and not self.hardware.is_door_closed()
                and not self.hardware.is_locked()
            ):

                if self.rfid_mode:

                    action = (
                        "Parcel placement"
                        if self.delivery_session
                        else "Parcel removal"
                    )

                    print(
                        f"[Simulation] {action} assumed. "
                        "Close the door to complete operation."
                    )

                else:

                    self.hardware.simulate_pickup()

            else:

                print("[System] Open the door first")

        elif choice == "6":

            self.hardware.simulate_door_close()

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

        # Secure the door first.

        try:

            if self.hardware.initialized:

                if self.hardware.is_door_closed():

                    self.hardware.lock()

                else:

                    print(
                        "[Warning] Door remains open"
                    )

        except Exception as error:

            print(
                f"[System] Shutdown error: {error}"
            )

        # Stop camera worker.

        camera_stopped = True

        try:

            if not config.SIMULATION_MODE:

                camera_stopped = self.camera_worker.stop()

                self.process_camera_results()

                if self.camera_busy:

                    self.record_event(
                        config.EVENT_ERROR
                    )

                    self.camera_busy = False

                    self.pending_camera_event_id = None

        except Exception as error:

            camera_stopped = False

            print(
                f"[Camera] Shutdown error: {error}"
            )

        # Stop dashboard and release hardware.

        finally:

            try:

                self.dashboard_worker.stop()

            finally:

                self.hardware.cleanup(
                    skip_camera=not camera_stopped
                )

        if not camera_stopped:

            print(
                "[Warning] Camera shutdown incomplete"
            )

        else:

            print(
                "[System] Shutdown completed"
            )


# ==================================
# Simulation menu
# ==================================

def show_menu():

    if getattr(
        config, "PARCEL_DETECTION_MODE", "ULTRASONIC"
    ) == "RFID":

        print("""
================================
       SMART PARCEL BOX
       RFID Simulation Mode
================================

1. Scan Delivery RFID Card
2. Scan Pickup RFID Card
3. Scan Unauthorized RFID Card
4. Open Door
5. Place / Remove Parcel (Simulated)
6. Close Door / Complete Operation
7. Show System State
8. Show Event History
9. Cancel Pickup
h. Show Menu
0. Exit

================================
""")
        return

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

    command_queue = queue.Queue()

    try:

        controller.initialize()

        if config.SIMULATION_MODE:

            show_menu()

            thread = threading.Thread(
                target=input_worker,
                args=(command_queue,),
                daemon=True
            )

            thread.start()

        else:

            print("==============================")
            print(" SMART PARCEL BOX")
            print(" Raspberry Pi Hardware Mode")
            print("==============================")
            print("[System] Monitoring hardware...")

        while controller.running:

            controller.process_events()

            if config.SIMULATION_MODE:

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

    except Exception as error:

        print(f"[System] Critical error: {error}")

        raise

    finally:

        controller.cleanup()


if __name__ == "__main__":

    main()
