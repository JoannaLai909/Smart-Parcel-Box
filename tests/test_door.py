
import unittest
from unittest.mock import patch

import config
from modules import door


class TestDoor(unittest.TestCase):

    def setUp(self):
        mode = patch.object(config, "SIMULATION_MODE", True)
        mode.start()
        self.addCleanup(mode.stop)
        self.addCleanup(door.cleanup)
        door.initialize()

    def test_initial_state(self):
        self.assertTrue(door.is_door_closed())

    def test_open_door(self):
        door.simulate_door_open()
        self.assertFalse(door.is_door_closed())

    def test_close_door(self):
        door.simulate_door_open()
        door.simulate_door_close()

        self.assertTrue(door.is_door_closed())

    def test_cleanup(self):
        door.cleanup()

        with self.assertRaises(RuntimeError):
            door.is_door_closed()


if __name__ == "__main__":
    unittest.main()
