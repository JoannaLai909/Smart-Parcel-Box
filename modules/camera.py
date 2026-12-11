
import subprocess
from datetime import datetime
from pathlib import Path

import config

PROJECT_DIR = Path(__file__).resolve().parent.parent
PHOTO_DIR = PROJECT_DIR / "photos"


def take_photo():
    """
    Capture a parcel photo.

    Returns:
        str: Saved image path.
    """
    photo_dir = Path(config.PHOTO_DIR)
    photo_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    photo_path = photo_dir / f"parcel_{timestamp}.jpg"

    command = [
        "rpicam-still",
        "-n",
        "-t", "1000",
        "-o", str(photo_path)
    ]

    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=20
        )

        if not photo_path.exists() or photo_path.stat().st_size == 0:
            raise RuntimeError("Photo was not saved correctly")

        print(f"Photo saved: {photo_path}")
        return str(photo_path)

    except (subprocess.CalledProcessError,
            subprocess.TimeoutExpired) as error:
        print(f"Camera error: {error}")
        raise
