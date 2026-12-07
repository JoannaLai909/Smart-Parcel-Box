
"""
Database Test
Owner: Joanna
"""

from pathlib import Path
from tempfile import TemporaryDirectory

import config
from modules import database


def main():

    print("===== DATABASE TEST =====")

    original_path = config.DB_PATH

    try:
        with TemporaryDirectory() as temp_dir:

            config.DB_PATH = (
                Path(temp_dir) / "test_parcel_box.db"
            )

            # Initialize database
            database.initialize()

            # Simulate delivery
            database.save_event(
                config.EVENT_DELIVERY,
                "photos/test_parcel.jpg"
            )

            # Simulate unauthorized card
            database.save_event(
                config.EVENT_ACCESS_DENIED
            )

            # Simulate authorized card
            database.save_event(
                config.EVENT_ACCESS_GRANTED
            )

            # Simulate pickup
            database.save_event(
                config.EVENT_PICKUP
            )

            print("\n===== EVENT HISTORY =====")

            history = database.get_history()

            for event in history:
                print(event)

            print("\n===== LATEST DELIVERY =====")

            latest = database.get_latest_delivery()
            print(latest)

            # Verify saved data
            assert len(history) == 4

            assert history[0]["event_type"] == (
                config.EVENT_PICKUP
            )

            assert latest["event_type"] == (
                config.EVENT_DELIVERY
            )

            assert latest["photo_path"] == (
                "photos/test_parcel.jpg"
            )

            print("\n===== ALL TESTS PASSED =====")

    finally:
        config.DB_PATH = original_path


if __name__ == "__main__":
    main()
