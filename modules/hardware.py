
"""
Hardware Abstraction Layer
Owner: Joanna

Supports:
- Simulation mode
- Raspberry Pi hardware mode
- Unified hardware interfaces
"""

import config

from modules import rfid
from modules import servo
from modules import door
from modules import display


class Hardware:

    def __init__(self):

        self.simulation_mode = config.SIMULATION_MODE

        self.sensor = None
        self.camera = None

        self._cleanup_functions = []

        self._locked = None
        self.initialized = False

    # ==============================
    # Initialization
    # ==============================

    def initialize(self):

        try:

            if self.simulation_mode:

                from modules import simulation

                self.sensor = simulation
                self.camera = simulation

                self._cleanup_functions.append(
                    simulation.cleanup
                )

                simulation.initialize()

                print("[Hardware] Simulation mode")

            else:

                from modules import sensor
                from modules import camera

                self.sensor = sensor
                self.camera = camera

                # Compatible with Anna's current API
                sensor_cleanup = getattr(
                    sensor,
                    "cleanup",
                    getattr(sensor, "close_sensor", None)
                )

                if sensor_cleanup:
                    self._cleanup_functions.append(
                        sensor_cleanup
                    )

                if hasattr(sensor, "initialize"):
                    sensor.initialize()

                if hasattr(camera, "cleanup"):
                    self._cleanup_functions.append(
                        camera.cleanup
                    )

                if hasattr(camera, "initialize"):
                    camera.initialize()

                print("[Hardware] Raspberry Pi mode")

            # Initialize shared hardware modules
            for module in (rfid, door, servo, display):

                self._cleanup_functions.append(
                    module.cleanup
                )

                module.initialize()

            if self.is_door_closed():

                self.lock()

            else:

                raise RuntimeError(
                    "Pickup door is open during startup."
                )

            self.initialized = True

            print("[Hardware] Initialization completed")

        except Exception:

            self.cleanup()
            raise

    # ==============================
    # Parcel sensor
    # ==============================

    def detect_delivery(self):

        return self.sensor.detect_delivery()

    def is_parcel_present(self):

        return self.sensor.is_parcel_present()

    def get_sensor_state(self):

        if hasattr(self.sensor, "get_sensor_state"):

            return self.sensor.get_sensor_state()

        return (
            "OCCUPIED"
            if self.is_parcel_present()
            else "EMPTY"
        )

    # ==============================
    # Camera
    # ==============================

    def take_photo(self):

        return self.camera.take_photo()

    # ==============================
    # RFID
    # ==============================

    def read_card(self):

        return rfid.read_card()

    def verify_card(self, uid):

        return rfid.verify_card(uid)

    # ==============================
    # Servo
    # ==============================

    def lock(self):

        if not self.is_door_closed():

            raise RuntimeError(
                "Cannot lock while door is open."
            )

        self._locked = None

        servo.lock()

        self._locked = True

    def unlock(self):

        self._locked = None

        servo.unlock()

        self._locked = False

    def is_locked(self):

        return self._locked

    # ==============================
    # Door sensor
    # ==============================

    def is_door_closed(self):

        return door.is_door_closed()

    # ==============================
    # LCD and LED
    # ==============================

    def show_status(self, status):

        display.show_status(status)

    # ==============================
    # Simulation commands
    # ==============================

    def require_simulation(self):

        if not self.simulation_mode:

            raise RuntimeError(
                "Simulation mode is disabled."
            )

    def simulate_delivery(self):

        self.require_simulation()

        return self.sensor.simulate_delivery()

    def simulate_pickup(self):

        self.require_simulation()

        return self.sensor.simulate_pickup()

    def simulate_card(self, uid):

        self.require_simulation()

        rfid.simulate_card(uid)

    def simulate_door_open(self):

        self.require_simulation()

        door.simulate_door_open()

    def simulate_door_close(self):

        self.require_simulation()

        door.simulate_door_close()

    # ==============================
    # Cleanup
    # ==============================

    def cleanup(self):

        for cleanup_function in reversed(
            self._cleanup_functions
        ):

            try:

                cleanup_function()

            except Exception as error:

                print(
                    f"[Hardware] Cleanup error: {error}"
                )

        self._cleanup_functions.clear()

        self.initialized = False
        self._locked = None

        print("[Hardware] Cleaned up")
