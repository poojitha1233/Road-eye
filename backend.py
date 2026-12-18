"""Pure validation helpers for Road Eye report input."""

import math
from datetime import datetime, timezone
from numbers import Real
from pathlib import Path

import db


SUPPORTED_ISSUE_TYPES = {
    "pothole",
    "cracked_surface",
    "damaged_surface",
    "standing_water",
    "debris",
    "faded_markings",
    "other",
    "uncertain",
}
SUPPORTED_SEVERITIES = {"low", "medium", "high", "uncertain"}
SUPPORTED_IMAGE_MIME_TYPES = {"image/jpeg", "image/png"}
MAX_DESCRIPTION_LENGTH = 500
MAX_IMAGE_SIZE = 5 * 1024 * 1024


def validate_issue_category(issue_type: object) -> str | None:
    """Return an error when the issue category is unsupported."""
    if not isinstance(issue_type, str) or issue_type not in SUPPORTED_ISSUE_TYPES:
        return "Choose a supported issue category."
    return None


def validate_description(description: object) -> str | None:
    """Return an error when the description length is invalid."""
    if not isinstance(description, str):
        return "Description must be text."
    if not 1 <= len(description.strip()) <= MAX_DESCRIPTION_LENGTH:
        return "Description must contain between 1 and 500 characters."
    return None


def validate_severity(severity: object) -> str | None:
    """Return an error when the severity is unsupported."""
    if not isinstance(severity, str) or severity not in SUPPORTED_SEVERITIES:
        return "Choose low, medium, high, or uncertain severity."
    return None


def validate_coordinates(latitude: object, longitude: object) -> list[str]:
    """Return errors for coordinates outside their valid ranges."""
    errors = []
    if (
        isinstance(latitude, bool)
        or not isinstance(latitude, Real)
        or not -90 <= latitude <= 90
    ):
        errors.append("Latitude must be a number from -90 to 90.")
    if (
        isinstance(longitude, bool)
        or not isinstance(longitude, Real)
        or not -180 <= longitude <= 180
    ):
        errors.append("Longitude must be a number from -180 to 180.")
    return errors


def validate_image(
    image_data: object,
    image_mime_type: object,
    required: bool = False,
) -> list[str]:
    """Return errors for an unsupported, oversized, or missing image."""
    if image_data is None and image_mime_type is None:
        if required:
            return ["A road image is required."]
        return []

    errors = []
    if not isinstance(image_data, bytes):
        errors.append("Image data must be JPEG or PNG bytes.")
    elif len(image_data) > MAX_IMAGE_SIZE:
        errors.append("Image must be no larger than 5 MB.")

    if (
        not isinstance(image_mime_type, str)
        or image_mime_type not in SUPPORTED_IMAGE_MIME_TYPES
    ):
        errors.append("Image type must be image/jpeg or image/png.")
    return errors


def validate_report_input(
    issue_type: object,
    description: object,
    severity: object,
    latitude: object,
    longitude: object,
    image_data: object = None,
    image_mime_type: object = None,
    require_image: bool = False,
) -> list[str]:
    """Return all actionable validation errors for report input."""
    errors = []

    category_error = validate_issue_category(issue_type)
    if category_error:
        errors.append(category_error)

    description_error = validate_description(description)
    if description_error:
        errors.append(description_error)

    severity_error = validate_severity(severity)
    if severity_error:
        errors.append(severity_error)

    errors.extend(validate_coordinates(latitude, longitude))
    errors.extend(validate_image(image_data, image_mime_type, require_image))
    return errors


def create_report(
    issue_type: object,
    description: object,
    severity: object,
    latitude: object,
    longitude: object,
    image_data: object = None,
    image_mime_type: object = None,
    confidence: float | None = None,
    database_path: str | Path = db.DEFAULT_DATABASE_PATH,
) -> int:
    """Validate and save one report, returning its ID after commit."""
    if isinstance(description, str):
        description = description.strip()
    errors = validate_report_input(
        issue_type,
        description,
        severity,
        latitude,
        longitude,
        image_data,
        image_mime_type,
    )
    if errors:
        raise ValueError(" ".join(errors))

    connection = db.connect_database(database_path)
    try:
        created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        return db.insert_report(
            connection,
            created_at,
            issue_type,
            description,
            severity,
            confidence,
            latitude,
            longitude,
            image_data,
            image_mime_type,
        )
    finally:
        connection.close()


def list_reports(
    database_path: str | Path = db.DEFAULT_DATABASE_PATH,
) -> list[dict[str, object]]:
    """Return saved reports without image bytes."""
    connection = db.connect_database(database_path)
    try:
        return db.list_reports(connection)
    finally:
        connection.close()


def summarize_dashboard(
    reports: list[dict[str, object]],
) -> dict[str, object]:
    """Return report counts and issue-category totals for the dashboard."""
    summary: dict[str, object] = {
        "total": len(reports),
        "pending": 0,
        "resolved": 0,
        "categories": {},
    }
    category_counts = summary["categories"]
    if not isinstance(category_counts, dict):
        return summary

    for report in reports:
        status = report.get("status", "pending")
        if status == "resolved":
            summary["resolved"] = int(summary["resolved"]) + 1
        else:
            summary["pending"] = int(summary["pending"]) + 1

        issue_type = report.get("issue_type", "uncertain")
        category_counts[str(issue_type)] = category_counts.get(str(issue_type), 0) + 1

    return summary


def group_similar_reports(
    reports: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Group reports by category and two-decimal coordinate buckets."""
    groups = {}
    for report in reports:
        key = (
            report["issue_type"],
            math.floor(float(report["latitude"]) * 100) / 100,
            math.floor(float(report["longitude"]) * 100) / 100,
        )
        if key not in groups:
            groups[key] = {
                "issue_type": key[0],
                "latitude_bucket": key[1],
                "longitude_bucket": key[2],
                "count": 0,
                "report_ids": [],
            }
        groups[key]["count"] += 1
        groups[key]["report_ids"].append(report["id"])

    return sorted(
        groups.values(),
        key=lambda group: (
            group["issue_type"],
            group["latitude_bucket"],
            group["longitude_bucket"],
        ),
    )


def save_chat_message(
    session_id: object,
    role: object,
    content: object,
    database_path: str | Path = db.DEFAULT_DATABASE_PATH,
) -> int:
    """Validate and save one chat message."""
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("A valid anonymous session ID is required.")
    if not isinstance(role, str) or role not in {"user", "assistant"}:
        raise ValueError("Chat role must be user or assistant.")
    if not isinstance(content, str) or not 1 <= len(content) <= 10000:
        raise ValueError("Chat content must contain between 1 and 10000 characters.")

    connection = db.connect_database(database_path)
    try:
        created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        return db.insert_chat_message(
            connection,
            session_id,
            role,
            content,
            created_at,
        )
    finally:
        connection.close()


def get_chat_history(
    session_id: object,
    database_path: str | Path = db.DEFAULT_DATABASE_PATH,
) -> list[dict[str, object]]:
    """Return one anonymous session's chat history."""
    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("A valid anonymous session ID is required.")

    connection = db.connect_database(database_path)
    try:
        return db.list_chat_messages(connection, session_id)
    finally:
        connection.close()
