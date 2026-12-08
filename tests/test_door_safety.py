
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import config

from main import ParcelBoxController
from modules import database


class TestDoorSafety(unittest.TestCase):

    def setUp(self):

        self.temp_dir = TemporaryDirectory()

        self.addCleanup(
            self.temp_dir.cleanup
        )

        root = Path(self.temp_dir.name)

        settings = {
            "SIMULATION_MODE": True,
            "DB_PATH": root / "test.db",
            "PHOTO_DIR": root / "photos"
        }

        self.config_patch = patch.multiple(
            config,
            **settings
        )

        self.config_patch.start()

        self.addCleanup(
            self.config_patch.stop
        )

        self.dashboard_patch = patch(
            "modules.dashboard.update_dashboard",
            return_value=True
        )

        self.dashboard_patch.start()

        self.addCleanup(
            self.dashboard_patch.stop
        )

        self.controller = ParcelBoxController()

        self.addCleanup(
            self.controller.cleanup
        )

        self.controller.initialize()

    def test_unexpected_door_open(self):

        self.controller.hardware.simulate_door_open()

        self.controller.process_events()

        self.assertTrue(
            self.controller.unexpected_door_open
        )

        self.assertEqual(
            self.controller.status,
            config.STATUS_ERROR
        )

        events = database.get_history()

        self.assertEqual(
            events[0]["event_type"],
            config.EVENT_ERROR
        )

    def test_unexpected_door_close(self):

        self.controller.hardware.simulate_door_open()

        self.controller.process_events()

        self.controller.hardware.simulate_door_close()

        self.controller.process_events()

        self.assertFalse(
            self.controller.unexpected_door_open
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertEqual(
            self.controller.status,
            config.STATUS_EMPTY
        )

    def test_no_duplicate_error(self):

        self.controller.hardware.simulate_door_open()

        for _ in range(10):

            self.controller.process_events()

        errors = [
            event
            for event in database.get_history()
            if event["event_type"] == config.EVENT_ERROR
        ]

        self.assertEqual(
            len(errors),
            1
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
