"""Activity file export/download tools - FIT, GPX, TCX, KML, CSV."""

import os
from pathlib import Path

from garminconnect import Garmin

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


def _get_export_dir() -> Path:
    """Get the export directory, creating it if needed."""
    export_dir = Path(
        os.getenv("GARMIN_EXPORT_DIR", "~/garmin-exports")
    ).expanduser().resolve()
    export_dir.mkdir(parents=True, exist_ok=True)
    return export_dir


def _download_activity_file(
    activity_id: str, dl_format, extension: str, format_name: str
) -> str:
    """Generic helper to download an activity file in a given format."""
    client = get_client()

    # First get activity info for a descriptive filename
    ok, activity, err = safe_garmin_call(client.get_activity, activity_id)
    if ok and activity:
        activity_type = activity.get("activityType", {}).get("typeKey", "activity")
        date = activity.get("startTimeLocal", "unknown")[:10]
    else:
        activity_type = "activity"
        date = "unknown"

    ok, data, err = safe_garmin_call(client.download_activity, activity_id, dl_format)
    if not ok:
        return f"Error downloading {format_name} file: {err}"

    export_dir = _get_export_dir()
    filename = f"{activity_id}_{activity_type}_{date}.{extension}"
    filepath = export_dir / filename

    with open(filepath, "wb") as f:
        f.write(data)

    return f"{format_name} file saved to: {filepath}"


@mcp.tool()
def download_activity_fit(activity_id: str) -> str:
    """Download a FIT file for a specific activity.
    Saves the original FIT file (as ZIP) and returns the file path.
    The FIT file contains the raw sensor data from the Garmin device.
    """
    return _download_activity_file(
        activity_id,
        Garmin.ActivityDownloadFormat.ORIGINAL,
        "zip",
        "FIT (ZIP)",
    )


@mcp.tool()
def download_activity_gpx(activity_id: str) -> str:
    """Download a GPX file for a specific activity.
    Saves the GPX track file and returns the file path.
    GPX files contain GPS coordinates and are useful for mapping.
    """
    return _download_activity_file(
        activity_id,
        Garmin.ActivityDownloadFormat.GPX,
        "gpx",
        "GPX",
    )


@mcp.tool()
def download_activity_tcx(activity_id: str) -> str:
    """Download a TCX file for a specific activity.
    Saves the TCX file and returns the file path.
    TCX files contain GPS + heart rate + cadence data.
    """
    return _download_activity_file(
        activity_id,
        Garmin.ActivityDownloadFormat.TCX,
        "tcx",
        "TCX",
    )


@mcp.tool()
def download_activity_kml(activity_id: str) -> str:
    """Download a KML file for a specific activity.
    Saves the KML file and returns the file path.
    KML files can be opened in Google Earth and similar tools.
    """
    return _download_activity_file(
        activity_id,
        Garmin.ActivityDownloadFormat.KML,
        "kml",
        "KML",
    )


@mcp.tool()
def download_activity_csv(activity_id: str) -> str:
    """Download a CSV file for a specific activity.
    Saves the CSV file and returns the file path.
    CSV files contain tabular activity data for spreadsheet analysis.
    """
    return _download_activity_file(
        activity_id,
        Garmin.ActivityDownloadFormat.CSV,
        "csv",
        "CSV",
    )
