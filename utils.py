# utils.py
"""Utility functions."""

from datetime import datetime


def format_datetime(iso_str: str) -> str:
    """Format ISO datetime string into human readable form."""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return iso_str
