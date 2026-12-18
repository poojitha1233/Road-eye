"""Local FastAPI endpoints for Road Eye reports."""

import os
import sqlite3
from pathlib import Path

import backend
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field


DATABASE_PATH = Path(
    os.getenv("ROAD_EYE_DATABASE_PATH", str(backend.db.DEFAULT_DATABASE_PATH))
)
app = FastAPI(title="Road Eye API")


class ReportRequest(BaseModel):
    issue_type: str
    description: str
    severity: str
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    latitude: float
    longitude: float


def _public_report(report: dict[str, object]) -> dict[str, object]:
    """Return report fields that are safe for API responses."""
    return {
        "id": report["id"],
        "created_at": report["created_at"],
        "issue_type": report["issue_type"],
        "description": report["description"],
        "severity": report["severity"],
        "latitude": report["latitude"],
        "longitude": report["longitude"],
    }


@app.get("/health")
def health() -> dict[str, str]:
    try:
        backend.list_reports(DATABASE_PATH)
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ok", "database": "ready"}


@app.post("/reports", status_code=201)
def create_report(request: ReportRequest) -> dict[str, object]:
    try:
        report_id = backend.create_report(
            issue_type=request.issue_type,
            description=request.description,
            severity=request.severity,
            latitude=request.latitude,
            longitude=request.longitude,
            confidence=request.confidence,
            database_path=DATABASE_PATH,
        )
        reports = backend.list_reports(DATABASE_PATH)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from None
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail="Report could not be saved") from None

    for report in reports:
        if report["id"] == report_id:
            return _public_report(report)

    raise HTTPException(status_code=500, detail="Report could not be saved")


@app.get("/reports")
def get_reports(
    issue_type: str | None = Query(default=None),
) -> dict[str, list[dict[str, object]]]:
    if issue_type is not None:
        error = backend.validate_issue_category(issue_type)
        if error:
            raise HTTPException(status_code=422, detail=error)

    try:
        reports = backend.list_reports(DATABASE_PATH)
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail="Reports unavailable") from None

    if issue_type is not None:
        reports = [report for report in reports if report["issue_type"] == issue_type]
    return {"reports": [_public_report(report) for report in reports]}
