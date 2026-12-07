
"""
Dashboard Communication Module
Owner: Joanna

Send system status and event history
to Node-RED using HTTP POST.
"""

import json
import base64
import mimetypes

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

from modules import database


DASHBOARD_URL = (
    "http://127.0.0.1:1880/parcel/update"
)


def encode_photo(photo_path):
    """Convert a local photo into a data URL."""

    if not photo_path:
        return None

    path = Path(photo_path)

    if not path.is_file():
        return None

    mime_type, _ = mimetypes.guess_type(
        str(path)
    )

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/svg+xml"
    }

    if mime_type not in allowed_types:
        return None

    encoded = base64.b64encode(
        path.read_bytes()
    ).decode("utf-8")

    return (
        f"data:{mime_type};base64,{encoded}"
    )


def format_history():

    event_names = {
        "DELIVERY": "Parcel Delivery",
        "PICKUP": "Parcel Pickup",
        "ACCESS_GRANTED": "RFID Verification",
        "ACCESS_DENIED": "RFID Verification",
        "ERROR": "System Error"
    }

    result_names = {
        "DELIVERY": "Success",
        "PICKUP": "Success",
        "ACCESS_GRANTED": "Granted",
        "ACCESS_DENIED": "Denied",
        "ERROR": "Failed"
    }

    history = []

    for event in database.get_history():

        event_type = event["event_type"]

        history.append({
            "Time": event["timestamp"],
            "Event": event_names.get(
                event_type, event_type
            ),
            "Result": result_names.get(
                event_type, "Unknown"
            )
        })

    return history


def update_dashboard(system_state):
    """Send current system data to Node-RED."""

    try:

        data = dict(system_state)

        data["photo"] = encode_photo(
            data.get("photo_path")
        )

        data.pop("photo_path", None)

        data["history"] = format_history()

        body = json.dumps(data).encode("utf-8")

        request = Request(
            DASHBOARD_URL,
            data=body,
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        with urlopen(
            request,
            timeout=3
        ) as response:

            response.read()

        print("[Dashboard] Updated successfully")

        return True

    except (URLError, OSError, ValueError) as error:

        print(
            f"[Dashboard] Update failed: {error}"
        )

        return False
