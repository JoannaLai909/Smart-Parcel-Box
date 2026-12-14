
"""
Smart Parcel Box - System Integration Test
Owner: Joanna
"""

import time
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import config

from main import ParcelBoxController
from modules import database
from modules import simulation
from modules import rfid
from modules import servo
from modules import door


class TestParcelBoxSystem(unittest.TestCase):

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


        self.temp_dir = TemporaryDirectory()

        self.original_db = config.DB_PATH
        self.original_photo = config.PHOTO_DIR

        config.DB_PATH = (
            Path(self.temp_dir.name) / "test.db"
        )

        config.PHOTO_DIR = (
            Path(self.temp_dir.name) / "photos"
        )

        self.dashboard_patch = patch(
            "modules.dashboard.update_dashboard",
            return_value=True
        )

        self.dashboard_patch.start()

        self.controller = ParcelBoxController()
        self.controller.initialize()

    def tearDown(self):

        try:
            self.controller.cleanup()

        finally:
            self.dashboard_patch.stop()

            config.DB_PATH = self.original_db
            config.PHOTO_DIR = self.original_photo

            self.temp_dir.cleanup()

    def deliver_parcel(self):

        simulation.simulate_delivery()
        self.controller.process_events()

    def scan_card(self, uid):

        rfid.simulate_card(uid)
        self.controller.process_events()

    def count_events(self, event_type):

        return sum(
            event["event_type"] == event_type
            for event in database.get_history()
        )

    # Test 1: Initial state
    def test_initial_state(self):

        self.assertFalse(
            simulation.is_parcel_present()
        )

        self.assertTrue(servo.is_locked())
        self.assertTrue(door.is_door_closed())

    # Test 2: Parcel delivery
    def test_delivery(self):

        self.deliver_parcel()

        self.assertTrue(
            simulation.is_parcel_present()
        )

        self.assertEqual(
            self.controller.status,
            config.STATUS_PARCEL_ARRIVED
        )

        self.assertTrue(
            Path(self.controller.latest_photo).exists()
        )

        self.assertEqual(
            self.count_events(config.EVENT_DELIVERY),
            1
        )

    # Test 3: Duplicate delivery
    def test_duplicate_delivery(self):

        self.deliver_parcel()
        self.deliver_parcel()

        self.assertEqual(
            self.count_events(config.EVENT_DELIVERY),
            1
        )

    # Test 4: Unauthorized RFID
    def test_unauthorized_card(self):

        self.deliver_parcel()
        self.scan_card("000000000")

        self.assertTrue(servo.is_locked())

        self.assertEqual(
            self.count_events(config.EVENT_ACCESS_DENIED),
            1
        )

    # Test 5: Authorized RFID
    def test_authorized_card(self):

        self.deliver_parcel()
        self.scan_card("123456789")

        self.assertFalse(servo.is_locked())

        self.assertTrue(
            self.controller.pickup_session
        )

    # Test 6: Unlock timeout
    def test_unlock_timeout(self):

        self.deliver_parcel()
        self.scan_card("123456789")

        self.controller.unlock_deadline = (
            time.monotonic() - 1
        )

        self.controller.process_events()

        self.assertTrue(servo.is_locked())

        self.assertFalse(
            self.controller.pickup_session
        )

        self.assertTrue(
            simulation.is_parcel_present()
        )

    # Test 7: Do not lock an open door
    def test_open_door_timeout(self):

        self.deliver_parcel()
        self.scan_card("123456789")

        door.simulate_door_open()
        self.controller.process_events()

        self.controller.unlock_deadline = (
            time.monotonic() - 1
        )

        self.controller.process_events()

        self.assertFalse(servo.is_locked())

    # Test 8: Close door without pickup
    def test_parcel_remains(self):

        self.deliver_parcel()
        self.scan_card("123456789")

        door.simulate_door_open()
        self.controller.process_events()

        door.simulate_door_close()
        self.controller.process_events()

        self.assertTrue(servo.is_locked())

        self.assertTrue(
            simulation.is_parcel_present()
        )

        self.assertEqual(
            self.count_events(config.EVENT_PICKUP),
            0
        )

    # Test 9: Complete pickup
    def test_complete_pickup(self):

        self.deliver_parcel()
        self.scan_card("123456789")

        door.simulate_door_open()
        self.controller.process_events()

        simulation.simulate_pickup()

        door.simulate_door_close()
        self.controller.process_events()

        self.assertTrue(servo.is_locked())

        self.assertFalse(
            simulation.is_parcel_present()
        )

        self.assertFalse(
            self.controller.pickup_session
        )

        self.assertEqual(
            self.count_events(config.EVENT_PICKUP),
            1
        )

    # Test 10: Delivery data recovery
    def test_data_recovery(self):

        self.deliver_parcel()

        original_photo = self.controller.latest_photo
        original_time = self.controller.delivery_time

        self.controller.latest_photo = None
        self.controller.delivery_time = None

        self.controller.restore_delivery_data()

        self.assertEqual(
            self.controller.latest_photo,
            original_photo
        )

        self.assertEqual(
            self.controller.delivery_time,
            original_time
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
