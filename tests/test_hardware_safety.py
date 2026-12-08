
import unittest

from unittest.mock import patch

import config

from modules.hardware import Hardware


class TestHardwareSafety(unittest.TestCase):

    def setUp(self):

        self.mode_patch = patch.object(
            config,
            "SIMULATION_MODE",
            True
        )

        self.mode_patch.start()

        self.hardware = Hardware()

    def tearDown(self):

        self.hardware.cleanup()

        self.mode_patch.stop()

    def test_open_door_during_startup(self):

        with patch(
            "modules.door.is_door_closed",
            return_value=False
        ):

            with patch(
                "modules.servo.initialize"
            ) as servo_initialize:

                with self.assertRaises(RuntimeError):

                    self.hardware.initialize()

                servo_initialize.assert_not_called()

        self.assertFalse(
            self.hardware.initialized
        )

    def test_closed_door_during_startup(self):

        self.hardware.initialize()

        self.assertTrue(
            self.hardware.initialized
        )

        self.assertTrue(
            self.hardware.is_locked()
        )

    def test_invalid_door_sensor_state(self):

        with patch(
            "modules.door.is_door_closed",
            return_value=None
        ):

            with patch(
                "modules.servo.initialize"
            ) as servo_initialize:

                with self.assertRaises(RuntimeError):

                    self.hardware.initialize()

                servo_initialize.assert_not_called()

    def test_initialization_failure_cleanup(self):

        with patch(
            "modules.rfid.initialize",
            side_effect=RuntimeError(
                "RFID initialization failed"
            )
        ):

            with self.assertRaises(RuntimeError):

                self.hardware.initialize()

        self.assertFalse(
            self.hardware.initialized
        )

        self.assertIsNone(
            self.hardware.is_locked()
        )

        self.assertEqual(
            self.hardware._cleanup_functions,
            []
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
