"""SQLite connection and schema setup for Road Eye."""

import sqlite3
from pathlib import Path


DEFAULT_DATABASE_PATH = Path("road_eye.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    issue_type TEXT NOT NULL CHECK (issue_type IN (
        'pothole', 'cracked_surface', 'damaged_surface', 'standing_water',
        'debris', 'faded_markings', 'other', 'uncertain'
    )),
    description TEXT NOT NULL CHECK (length(description) BETWEEN 1 AND 500),
    severity TEXT NOT NULL CHECK (
        severity IN ('low', 'medium', 'high', 'uncertain')
    ),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (
        status IN ('pending', 'resolved')
    ),
    confidence REAL CHECK (
        confidence IS NULL OR confidence BETWEEN 0.0 AND 1.0
    ),
    latitude REAL NOT NULL CHECK (latitude BETWEEN -90.0 AND 90.0),
    longitude REAL NOT NULL CHECK (longitude BETWEEN -180.0 AND 180.0),
    image_data BLOB,
    image_mime_type TEXT CHECK (
        image_mime_type IS NULL OR
        image_mime_type IN ('image/jpeg', 'image/png')
    ),
    CHECK (
        (image_data IS NULL AND image_mime_type IS NULL) OR
        (image_data IS NOT NULL AND image_mime_type IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL CHECK (length(content) BETWEEN 1 AND 10000),
    created_at TEXT NOT NULL,
    report_id INTEGER,
    FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_reports_created_at
    ON reports(created_at);
CREATE INDEX IF NOT EXISTS idx_reports_issue_location
    ON reports(issue_type, latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_chat_session_created
    ON chat_messages(session_id, created_at);
"""


def connect_database(database_path: str | Path = DEFAULT_DATABASE_PATH) -> sqlite3.Connection:
    """Return a configured connection and initialize the schema."""
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_SQL)
    report_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(reports)").fetchall()
    }
    if "status" not in report_columns:
        connection.execute(
            """
            ALTER TABLE reports
            ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'resolved'))
            """
        )
    connection.commit()
    return connection


def insert_report(
    connection: sqlite3.Connection,
    created_at: str,
    issue_type: str,
    description: str,
    severity: str,
    confidence: float | None,
    latitude: float,
    longitude: float,
    image_data: bytes | None,
    image_mime_type: str | None,
) -> int:
    """Insert one report and return its ID after commit."""
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO reports (
                created_at, issue_type, description, severity, confidence,
                latitude, longitude, image_data, image_mime_type, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
            """,
            (
                created_at,
                issue_type,
                description,
                severity,
                confidence,
                latitude,
                longitude,
                image_data,
                image_mime_type,
            ),
        )
        report_id = cursor.lastrowid
    return report_id


def list_reports(connection: sqlite3.Connection) -> list[dict[str, object]]:
    """Return reports newest first without image bytes."""
    rows = connection.execute(
        """
        SELECT id, created_at, issue_type, description, severity, confidence,
               latitude, longitude, image_mime_type, status
        FROM reports
        ORDER BY created_at DESC, id DESC
        """
    ).fetchall()
    columns = [
        "id",
        "created_at",
        "issue_type",
        "description",
        "severity",
        "confidence",
        "latitude",
        "longitude",
        "image_mime_type",
        "status",
    ]
    return [dict(zip(columns, row)) for row in rows]


def insert_chat_message(
    connection: sqlite3.Connection,
    session_id: str,
    role: str,
    content: str,
    created_at: str,
) -> int:
    """Insert one chat message and return its ID after commit."""
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO chat_messages (session_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, role, content, created_at),
        )
        message_id = cursor.lastrowid
    return message_id


def list_chat_messages(
    connection: sqlite3.Connection,
    session_id: str,
) -> list[dict[str, object]]:
    """Return one anonymous session's messages in chronological order."""
    rows = connection.execute(
        """
        SELECT id, session_id, role, content, created_at
        FROM chat_messages
        WHERE session_id = ?
        ORDER BY created_at ASC, id ASC
        """,
        (session_id,),
    ).fetchall()
    columns = ["id", "session_id", "role", "content", "created_at"]
    return [dict(zip(columns, row)) for row in rows]
