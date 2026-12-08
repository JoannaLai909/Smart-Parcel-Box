
"""
Hardware Abstraction Layer
Owner: Joanna

Supports:
- Simulation mode
- Raspberry Pi hardware mode
- Unified hardware interfaces
- Safe initialization
- Safe door locking
- Hardware resource cleanup
"""

import config


class Hardware:

    def __init__(self):

        self.simulation_mode = config.SIMULATION_MODE

        self.sensor = None
        self.camera = None

        self.rfid = None
        self.servo = None
        self.door = None
        self.display = None

        self._cleanup_functions = []

        self._locked = None
        self.initialized = False

    # ==============================
    # Module initialization
    # ==============================

    def _initialize_module(self, module):

        cleanup = getattr(
            module, "cleanup", None
        )

        if cleanup is not None:

            self._cleanup_functions.append(
                cleanup
            )

        module.initialize()

    # ==============================
    # Hardware initialization
    # ==============================

    def initialize(self):

        if self.initialized:
            return

        try:

            from modules import rfid
            from modules import servo
            from modules import door
            from modules import display

            self.rfid = rfid
            self.servo = servo
            self.door = door
            self.display = display

            # Initialize parcel sensor and camera.

            if self.simulation_mode:

                from modules import simulation

                self.sensor = simulation
                self.camera = simulation

                self._initialize_module(
                    simulation
                )

                print("[Hardware] Simulation mode")

            else:

                from modules import sensor
                from modules import camera

                self.sensor = sensor
                self.camera = camera

                # Compatible with Anna's current API.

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

            # Initialize door sensor before servo.

            self._initialize_module(
                self.door
            )

            if not self.is_door_closed():

                raise RuntimeError(
                    "Pickup door is open during startup. "
                    "Close the door before starting."
                )

            # Initialize servo only when door is closed.

            self._initialize_module(
                self.servo
            )

            # Recheck door before locking.

            self.lock()

            # Initialize remaining modules.

            self._initialize_module(
                self.rfid
            )

            self._initialize_module(
                self.display
            )

            self.initialized = True

            print(
                "[Hardware] Initialization completed"
            )

        except Exception as error:

            print(
                f"[Hardware] Initialization failed: "
                f"{error}"
            )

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

        if hasattr(
            self.sensor,
            "get_sensor_state"
        ):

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

        return self.rfid.read_card()

    def verify_card(self, uid):

        return self.rfid.verify_card(uid)

    # ==============================
    # Servo
    # ==============================

    def lock(self):

        if not self.is_door_closed():

            raise RuntimeError(
                "Cannot lock while door is open."
            )

        self._locked = None

        self.servo.lock()

        self._locked = True

    def unlock(self):

        if not self.is_door_closed():

            raise RuntimeError(
                "Cannot start unlock while door is open."
            )

        self._locked = None

        self.servo.unlock()

        self._locked = False

    def is_locked(self):

        return self._locked

    # ==============================
    # Door sensor
    # ==============================

    def is_door_closed(self):

        if self.door is None:

            raise RuntimeError(
                "Door sensor is not initialized."
            )

        result = self.door.is_door_closed()

        if not isinstance(result, bool):

            raise RuntimeError(
                "Invalid door sensor state."
            )

        return result

    # ==============================
    # LCD and LED
    # ==============================

    def show_status(self, status):

        self.display.show_status(status)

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

        self.rfid.simulate_card(uid)

    def simulate_door_open(self):

        self.require_simulation()

        self.door.simulate_door_open()

    def simulate_door_close(self):

        self.require_simulation()

        self.door.simulate_door_close()

    # ==============================
    # Hardware cleanup
    # ==============================

    def cleanup(self, skip_camera=False):

        camera_cleanup = getattr(
            self.camera,
            "cleanup",
            None
        )

        deferred_cleanup = []

        for cleanup_function in reversed(
            self._cleanup_functions
        ):

            if (
                skip_camera
                and not self.simulation_mode
                and cleanup_function == camera_cleanup
            ):

                deferred_cleanup.append(
                    cleanup_function
                )

                print(
                    "[Hardware] Camera cleanup deferred"
                )

                continue

            try:

                cleanup_function()

            except Exception as error:

                print(
                    f"[Hardware] Cleanup error: "
                    f"{error}"
                )

        self._cleanup_functions = deferred_cleanup

        self.initialized = False
        self._locked = None

        print("[Hardware] Cleaned up")
