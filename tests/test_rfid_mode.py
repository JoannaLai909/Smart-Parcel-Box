
"""
RFID Parcel Detection Mode Tests
Owner: Joanna
"""

import time
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import config
from modules import database
from main import ParcelBoxController


class TestRFIDMode(unittest.TestCase):

    def setUp(self):

        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        settings = patch.multiple(
            config,
            SIMULATION_MODE=True,
            PARCEL_DETECTION_MODE="RFID",
            DB_PATH=Path(self.temp.name) / "test.db",
            PHOTO_DIR=Path(self.temp.name) / "photos"
        )

        settings.start()
        self.addCleanup(settings.stop)

        dashboard_patch = patch.multiple(
            "modules.dashboard.DashboardWorker",
            start=lambda self: None,
            submit=lambda self, state: True,
            stop=lambda self: None
        )

        dashboard_patch.start()
        self.addCleanup(dashboard_patch.stop)

        self.controller = ParcelBoxController()
        self.addCleanup(self.controller.cleanup)
        self.controller.initialize()

    def scan(self, uid):

        self.controller.hardware.simulate_card(uid)
        self.controller.process_events()

    def deliver(self):

        self.scan(config.DELIVERY_UID)

        if self.controller.delivery_session:

            self.controller.hardware.simulate_door_open()
            self.controller.process_events()

            self.controller.hardware.simulate_door_close()
            self.controller.process_events()

    def pickup_events(self):

        return [
            event for event in database.get_history()
            if event["event_type"] == config.EVENT_PICKUP
        ]

    def delivery_events(self):

        return [
            event for event in database.get_history()
            if event["event_type"] == config.EVENT_DELIVERY
        ]

    def test_initial_state(self):

        self.assertEqual(
            database.get_parcel_state(), "EMPTY"
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

    def test_delivery_card_unlocks(self):

        self.scan(config.DELIVERY_UID)

        self.assertTrue(
            self.controller.delivery_session
        )

        self.assertFalse(
            self.controller.hardware.is_locked()
        )

        self.assertEqual(
            len(self.delivery_events()), 0
        )

        self.assertEqual(
            database.get_parcel_state(), "EMPTY"
        )

    def test_delivery_timeout(self):

        self.scan(config.DELIVERY_UID)

        self.assertFalse(
            self.controller.hardware.is_locked()
        )

        self.controller.unlock_deadline = (
            time.monotonic() - 1
        )

        self.controller.process_events()

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertFalse(
            self.controller.delivery_session
        )

        self.assertEqual(
            len(self.delivery_events()), 0
        )

    def test_delivery_requires_door_cycle(self):

        self.scan(config.DELIVERY_UID)

        self.controller.process_events()

        self.assertEqual(
            len(self.delivery_events()), 0
        )

        self.controller.hardware.simulate_door_open()
        self.controller.process_events()

        self.assertEqual(
            self.controller.status,
            config.STATUS_DELIVERY_OPEN
        )

        self.assertEqual(
            len(self.delivery_events()), 0
        )

        self.controller.hardware.simulate_door_close()
        self.controller.process_events()

        self.assertEqual(
            len(self.delivery_events()), 1
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

    def test_occupancy_led(self):

        from modules import display

        self.assertEqual(
            display.get_led_status(), "GREEN"
        )

        self.deliver()

        self.assertEqual(
            display.get_led_status(), "RED"
        )

        self.scan(config.PICKUP_UID)

        self.assertEqual(
            display.get_led_status(), "RED"
        )

        self.controller.hardware.simulate_door_open()
        self.controller.process_events()

        self.controller.hardware.simulate_door_close()
        self.controller.process_events()

        self.assertEqual(
            display.get_led_status(), "GREEN"
        )

    def test_delivery_card(self):

        self.deliver()

        self.assertEqual(
            database.get_parcel_state(), "OCCUPIED"
        )

        self.assertEqual(
            self.controller.status,
            config.STATUS_PARCEL_ARRIVED
        )

        self.assertEqual(
            len(self.delivery_events()), 1
        )

    def test_delivery_photo(self):

        self.deliver()

        photo = self.delivery_events()[0]["photo_path"]

        self.assertIsNotNone(photo)
        self.assertTrue(Path(photo).is_file())

    def test_duplicate_delivery(self):

        self.deliver()
        self.deliver()

        self.assertEqual(
            len(self.delivery_events()), 1
        )

    def test_delivery_card_cannot_unlock(self):

        self.deliver()
        self.scan(config.DELIVERY_UID)

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertFalse(
            self.controller.pickup_session
        )

    def test_empty_box_pickup(self):

        self.scan(config.PICKUP_UID)

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertFalse(
            self.controller.pickup_session
        )

    def test_unauthorized_card(self):

        self.deliver()
        self.scan("00000000")

        self.assertEqual(
            self.controller.status,
            config.STATUS_ACCESS_DENIED
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

    def test_pickup_card_unlock(self):

        self.deliver()
        self.scan(config.PICKUP_UID)

        self.assertFalse(
            self.controller.hardware.is_locked()
        )

        self.assertTrue(
            self.controller.pickup_session
        )

    def test_complete_pickup(self):

        self.deliver()
        self.scan(config.PICKUP_UID)

        self.controller.hardware.simulate_door_open()
        self.controller.process_events()

        self.controller.hardware.simulate_door_close()
        self.controller.process_events()

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertEqual(
            database.get_parcel_state(), "EMPTY"
        )

        self.assertEqual(
            self.controller.status,
            config.STATUS_EMPTY
        )

        self.assertEqual(
            len(self.pickup_events()), 1
        )

    def test_unlock_timeout(self):

        self.deliver()
        self.scan(config.PICKUP_UID)

        self.assertFalse(
            self.controller.hardware.is_locked()
        )

        self.controller.unlock_deadline = (
            time.monotonic() - 1
        )

        self.controller.process_events()

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertFalse(
            self.controller.pickup_session
        )

        self.assertEqual(
            database.get_parcel_state(), "OCCUPIED"
        )

        self.assertEqual(
            len(self.pickup_events()), 0
        )

    def test_cancel_pickup(self):

        self.deliver()
        self.scan(config.PICKUP_UID)

        self.assertTrue(
            self.controller.cancel_pickup()
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

        self.assertEqual(
            database.get_parcel_state(), "OCCUPIED"
        )

        self.assertEqual(
            len(self.pickup_events()), 0
        )

    def test_restart_recovery(self):

        self.deliver()

        self.controller.cleanup()

        self.controller = ParcelBoxController()
        self.addCleanup(self.controller.cleanup)
        self.controller.initialize()

        self.assertEqual(
            self.controller.status,
            config.STATUS_PARCEL_ARRIVED
        )

        self.assertEqual(
            database.get_parcel_state(), "OCCUPIED"
        )

        self.assertIsNotNone(
            self.controller.latest_photo
        )

        self.assertTrue(
            self.controller.hardware.is_locked()
        )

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

        self.scan(config.DELIVERY_UID)

        self.assertEqual(
            len(self.delivery_events()), 0
        )

        self.controller.hardware.simulate_door_close()
        self.controller.process_events()

        self.assertFalse(
            self.controller.unexpected_door_open
        )


if __name__ == "__main__":

    unittest.main()
