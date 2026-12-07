
from pathlib import Path
from tempfile import TemporaryDirectory

import config
from modules import simulation


def main():

    print("===== SIMULATION TEST =====")

    original_photo_dir = config.PHOTO_DIR

    try:
        with TemporaryDirectory() as temp_dir:

            config.PHOTO_DIR = Path(temp_dir)

            simulation.initialize()

            assert not simulation.is_parcel_present()

            # Delivery
            assert simulation.simulate_delivery()
            assert simulation.is_parcel_present()
            assert simulation.detect_delivery()

            # Prevent duplicate delivery
            assert not simulation.detect_delivery()
            assert not simulation.simulate_delivery()

            # Camera
            photo_path = simulation.take_photo()

            assert Path(photo_path).exists()

            # Pickup
            assert simulation.simulate_pickup()
            assert not simulation.is_parcel_present()

            simulation.cleanup()

            print("\n===== ALL TESTS PASSED =====")

    finally:
        config.PHOTO_DIR = original_photo_dir


if __name__ == "__main__":
    main()
