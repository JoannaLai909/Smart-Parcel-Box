
import unittest
from unittest.mock import patch

import config
from modules import servo


class TestServo(unittest.TestCase):

    def setUp(self):
        mode = patch.object(config, "SIMULATION_MODE", True)
        mode.start()
        self.addCleanup(mode.stop)
        self.addCleanup(servo.cleanup)
        servo.initialize()

    def test_initial_state(self):
        self.assertTrue(servo.is_locked())

    def test_unlock(self):
        servo.unlock()
        self.assertFalse(servo.is_locked())

    def test_lock(self):
        servo.unlock()
        servo.lock()
        self.assertTrue(servo.is_locked())

    def test_cleanup(self):
        servo.cleanup()

        with self.assertRaises(RuntimeError):
            servo.unlock()


if __name__ == "__main__":
    unittest.main()
