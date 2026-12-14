
import unittest

import config

from modules.hardware import Hardware


class TestHardware(unittest.TestCase):

    def setUp(self):

        self.original_detection_mode = config.PARCEL_DETECTION_MODE
        self.original_simulation_mode = config.SIMULATION_MODE

        self.addCleanup(
            setattr,
            config,
            "PARCEL_DETECTION_MODE",
            self.original_detection_mode
        )

        self.addCleanup(
            setattr,
            config,
            "SIMULATION_MODE",
            self.original_simulation_mode
        )

        config.PARCEL_DETECTION_MODE = "ULTRASONIC"
        config.SIMULATION_MODE = True


        self.original_mode = config.SIMULATION_MODE

        config.SIMULATION_MODE = True

        self.hardware = Hardware()

        self.hardware.initialize()

    def tearDown(self):

        try:
            self.hardware.cleanup()
        finally:
            config.SIMULATION_MODE = self.original_mode

    def test_initial_state(self):

        self.assertTrue(
            self.hardware.is_locked()
        )

        self.assertTrue(
            self.hardware.is_door_closed()
        )

        self.assertFalse(
            self.hardware.is_parcel_present()
        )

    def test_delivery(self):

        self.hardware.simulate_delivery()

        self.assertTrue(
            self.hardware.detect_delivery()
        )

        self.assertTrue(
            self.hardware.is_parcel_present()
        )

        self.assertFalse(
            self.hardware.detect_delivery()
        )

    def test_rfid(self):

        self.hardware.simulate_card("123456789")

        uid = self.hardware.read_card()

        self.assertTrue(
            self.hardware.verify_card(uid)
        )

    def test_servo(self):

        self.hardware.unlock()

        self.assertFalse(
            self.hardware.is_locked()
        )

        self.hardware.lock()

        self.assertTrue(
            self.hardware.is_locked()
        )

    def test_open_door_lock_protection(self):

        self.hardware.unlock()

        self.hardware.simulate_door_open()

        with self.assertRaises(RuntimeError):

            self.hardware.lock()

        self.assertFalse(
            self.hardware.is_locked()
        )

        self.hardware.simulate_door_close()

        self.hardware.lock()

        self.assertTrue(
            self.hardware.is_locked()
        )

    def test_pickup(self):

        self.hardware.simulate_delivery()

        self.hardware.unlock()

        self.hardware.simulate_door_open()

        self.hardware.simulate_pickup()

        self.assertFalse(
            self.hardware.is_parcel_present()
        )

        self.hardware.simulate_door_close()

        self.hardware.lock()

        self.assertTrue(
            self.hardware.is_locked()
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
