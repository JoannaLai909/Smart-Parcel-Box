
"""
Database Module
Owner: Joanna

Functions:
- Initialize SQLite database
- Save system events
- Retrieve event history
- Retrieve the latest delivery
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from zoneinfo import ZoneInfo

import config


VALID_EVENTS = {
    config.EVENT_DELIVERY,
    config.EVENT_PICKUP,
    config.EVENT_ACCESS_GRANTED,
    config.EVENT_ACCESS_DENIED,
    config.EVENT_ERROR
}


def initialize():
    """Create the database and event table."""

    config.DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    photo_path TEXT
                )
            """)

    print("[Database] Initialized")


def save_event(event_type, photo_path=None):
    """Save an event and return its ID."""

    if event_type not in VALID_EVENTS:
        raise ValueError(
            f"Invalid event type: {event_type}"
        )

    timestamp = datetime.now(
        ZoneInfo("Asia/Taipei")
    ).isoformat(timespec="seconds")

    if photo_path is not None:
        photo_path = str(photo_path)

    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        with conn:
            cursor = conn.execute("""
                INSERT INTO events (
                    event_type,
                    timestamp,
                    photo_path
                )
                VALUES (?, ?, ?)
            """, (
                event_type,
                timestamp,
                photo_path
            ))

            event_id = cursor.lastrowid

    print(f"[Database] Event saved: {event_type}")

    return event_id


def get_history(limit=100):
    """Return event history, newest first."""

    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM events
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_latest_delivery():
    """Return the latest parcel delivery event."""

    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute("""
            SELECT *
            FROM events
            WHERE event_type = ?
            ORDER BY id DESC
            LIMIT 1
        """, (
            config.EVENT_DELIVERY,
        )).fetchone()

    return dict(row) if row else None


def update_event_photo(event_id, photo_path):
    """Update the photo path of a delivery event."""

    if photo_path is not None:
        photo_path = str(photo_path)

    with closing(sqlite3.connect(config.DB_PATH)) as conn:

        with conn:

            cursor = conn.execute("""
                UPDATE events
                SET photo_path = ?
                WHERE id = ?
                AND event_type = ?
            """, (
                photo_path,
                event_id,
                config.EVENT_DELIVERY
            ))

            updated = cursor.rowcount == 1

    if updated:

        print(
            f"[Database] Photo updated: Event {event_id}"
        )

    return updated


def get_parcel_state():
    """Restore parcel state from the latest parcel event."""

    with closing(sqlite3.connect(config.DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute("""
            SELECT event_type
            FROM events
            WHERE event_type IN (?, ?)
            ORDER BY id DESC
            LIMIT 1
        """, (
            config.EVENT_DELIVERY,
            config.EVENT_PICKUP
        )).fetchone()

    if row is None:
        return "EMPTY"

    if row["event_type"] == config.EVENT_DELIVERY:
        return "OCCUPIED"

    return "EMPTY"
