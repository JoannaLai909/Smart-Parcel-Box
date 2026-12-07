
import unittest
from unittest.mock import patch

import config
from modules import display


class TestDisplay(unittest.TestCase):

    def setUp(self):
        mode = patch.object(config, "SIMULATION_MODE", True)
        mode.start()
        self.addCleanup(mode.stop)
        self.addCleanup(display.cleanup)
        display.initialize()

    def test_initial_state(self):
        self.assertEqual(
            display.get_status(),
            config.STATUS_EMPTY
        )

    def test_parcel_arrived(self):
        display.show_status(config.STATUS_PARCEL_ARRIVED)
        self.assertEqual(display.get_led_status(), "GREEN")

    def test_access_granted(self):
        display.show_status(config.STATUS_ACCESS_GRANTED)
        self.assertEqual(display.get_led_status(), "GREEN")

    def test_access_denied(self):
        display.show_status(config.STATUS_ACCESS_DENIED)
        self.assertEqual(display.get_led_status(), "RED")

    def test_all_statuses(self):
        for status, (_, _, led) in display.STATUS_MAP.items():
            with self.subTest(status=status):
                display.show_status(status)
                self.assertEqual(display.get_status(), status)
                self.assertEqual(display.get_led_status(), led)

    def test_lcd_length(self):
        for line1, line2, _ in display.STATUS_MAP.values():
            self.assertLessEqual(len(line1), 16)
            self.assertLessEqual(len(line2), 16)

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            display.show_status("INVALID_STATUS")

    def test_cleanup(self):
        display.cleanup()

        self.assertEqual(display.get_led_status(), "OFF")

        with self.assertRaises(RuntimeError):
            display.show_status(config.STATUS_EMPTY)


if __name__ == "__main__":
    unittest.main()
