"""Database connection and session utilities."""

from typing import Generator
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, get_db


def test_connection() -> dict:
    """Tests the PostgreSQL database connection and PostGIS extension status.

    Returns:
        dict: Connection status metadata, PostgreSQL version, and PostGIS version.
    """
    if engine is None:
        return {
            "status": "error",
            "message": "Engine is not initialized.",
        }

    try:
        with engine.connect() as connection:
            pg_version_res = connection.execute(text("SELECT version();")).scalar()
            try:
                postgis_version_res = connection.execute(text("SELECT PostGIS_Version();")).scalar()
                postgis_status = "available"
            except Exception:
                postgis_version_res = None
                postgis_status = "unavailable"

            return {
                "status": "connected",
                "postgresql_version": pg_version_res,
                "postgis_status": postgis_status,
                "postgis_version": postgis_version_res,
            }
    except Exception as exc:
        return {
            "status": "error",
            "message": str(exc),
        }


__all__ = ["engine", "SessionLocal", "get_db", "test_connection"]
