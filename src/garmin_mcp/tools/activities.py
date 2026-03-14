"""Activity tools - listing, details, and splits."""

import json

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


def _format_duration(seconds: int | float | None) -> str:
    """Format seconds into a human-readable duration string."""
    if not seconds:
        return "N/A"
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    return f"{minutes}m {secs}s"


def _format_distance(meters: float | None) -> str:
    """Format distance in meters to km."""
    if not meters:
        return "N/A"
    km = meters / 1000
    return f"{km:.2f} km"


def _format_pace(speed_mps: float | None) -> str:
    """Format speed (m/s) as pace (min/km)."""
    if not speed_mps or speed_mps <= 0:
        return "N/A"
    pace_sec_per_km = 1000 / speed_mps
    pace_min = int(pace_sec_per_km // 60)
    pace_sec = int(pace_sec_per_km % 60)
    return f"{pace_min}:{pace_sec:02d} /km"


def _format_activity_summary(activity: dict) -> str:
    """Format a single activity into a readable summary line."""
    name = activity.get("activityName", "Unnamed")
    activity_type = activity.get("activityType", {}).get("typeKey", "unknown")
    date = activity.get("startTimeLocal", "N/A")
    duration = _format_duration(activity.get("duration"))
    distance = _format_distance(activity.get("distance"))
    calories = activity.get("calories", "N/A")
    avg_hr = activity.get("averageHR", "N/A")
    activity_id = activity.get("activityId", "N/A")

    return (
        f"  [{activity_id}] {name} ({activity_type})\n"
        f"    Date: {date} | Duration: {duration} | Distance: {distance}\n"
        f"    Calories: {calories} kcal | Avg HR: {avg_hr} bpm"
    )


@mcp.tool()
def get_recent_activities(count: int = 10) -> str:
    """Get the most recent activities/workouts.
    Returns activity name, type, date, duration, distance, calories, and average HR.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_activities, 0, count)
    if not ok:
        return f"Error: {err}"

    if not data:
        return "No recent activities found."

    lines = [f"Recent Activities (last {len(data)}):"]
    for i, activity in enumerate(data, 1):
        lines.append(f"\n{i}. {_format_activity_summary(activity)}")

    return "\n".join(lines)


@mcp.tool()
def get_activities_by_date(
    start_date: str, end_date: str, activity_type: str | None = None
) -> str:
    """Get activities within a date range (YYYY-MM-DD).
    Optionally filter by activity type (running, cycling, swimming, etc.).
    Returns activity name, type, date, duration, distance, and key metrics.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(
        client.get_activities_by_date, start_date, end_date, activity_type
    )
    if not ok:
        return f"Error: {err}"

    if not data:
        filter_msg = f" (type: {activity_type})" if activity_type else ""
        return f"No activities found from {start_date} to {end_date}{filter_msg}."

    lines = [f"Activities from {start_date} to {end_date} ({len(data)} found):"]
    for i, activity in enumerate(data, 1):
        lines.append(f"\n{i}. {_format_activity_summary(activity)}")

    return "\n".join(lines)


@mcp.tool()
def get_activity_details(activity_id: str) -> str:
    """Get detailed information for a specific activity by its ID.
    Returns comprehensive data including splits, HR zones, pace, elevation, etc.
    """
    client = get_client()

    # Get basic activity info
    ok, activity, err = safe_garmin_call(client.get_activity, activity_id)
    if not ok:
        return f"Error: {err}"

    # Get detailed metrics
    ok2, details, err2 = safe_garmin_call(client.get_activity_details, activity_id)

    name = activity.get("activityName", "Unnamed")
    activity_type = activity.get("activityType", {}).get("typeKey", "unknown")
    date = activity.get("startTimeLocal", "N/A")
    duration = _format_duration(activity.get("duration"))
    distance = _format_distance(activity.get("distance"))
    calories = activity.get("calories", "N/A")
    avg_hr = activity.get("averageHR", "N/A")
    max_hr = activity.get("maxHR", "N/A")
    avg_speed = activity.get("averageSpeed")
    max_speed = activity.get("maxSpeed")
    elevation_gain = activity.get("elevationGain", "N/A")
    elevation_loss = activity.get("elevationLoss", "N/A")
    avg_cadence = activity.get("averageRunningCadenceInStepsPerMinute", "N/A")
    training_effect_aerobic = activity.get("aerobicTrainingEffect", "N/A")
    training_effect_anaerobic = activity.get("anaerobicTrainingEffect", "N/A")
    vo2max = activity.get("vO2MaxValue", "N/A")

    lines = [
        f"Activity Details: {name}",
        f"- Type: {activity_type}",
        f"- Date: {date}",
        f"- Duration: {duration}",
        f"- Distance: {distance}",
        f"- Avg Pace: {_format_pace(avg_speed)}",
        f"- Max Pace: {_format_pace(max_speed)}",
        f"- Calories: {calories} kcal",
        f"- Avg HR: {avg_hr} bpm | Max HR: {max_hr} bpm",
        f"- Elevation: +{elevation_gain}m / -{elevation_loss}m",
        f"- Avg Cadence: {avg_cadence} spm",
        f"- Aerobic TE: {training_effect_aerobic} | Anaerobic TE: {training_effect_anaerobic}",
        f"- VO2 Max: {vo2max}",
    ]

    # Add HR zone breakdown if available from details
    if ok2 and details:
        hr_zones = details.get("heartRateZones")
        if hr_zones:
            lines.append("- HR Zones:")
            for zone in hr_zones:
                zone_num = zone.get("zoneNumber", "?")
                secs = zone.get("secsInZone", 0) or 0
                lines.append(f"  Zone {zone_num}: {_format_duration(secs)}")

    return "\n".join(lines)


@mcp.tool()
def get_activity_splits(activity_id: str) -> str:
    """Get split/lap data for a specific activity.
    Returns per-split pace, distance, elevation, heart rate.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_activity_splits, activity_id)
    if not ok:
        return f"Error: {err}"

    splits = data.get("lapDTOs", []) if isinstance(data, dict) else []
    if not splits:
        return f"No split data available for activity {activity_id}."

    lines = [f"Splits for Activity {activity_id} ({len(splits)} splits):"]

    for i, split in enumerate(splits, 1):
        distance = _format_distance(split.get("distance"))
        duration = _format_duration(split.get("duration"))
        avg_speed = split.get("averageSpeed")
        pace = _format_pace(avg_speed)
        avg_hr = split.get("averageHR", "N/A")
        max_hr = split.get("maxHR", "N/A")
        elevation_gain = split.get("elevationGain", "N/A")
        calories = split.get("calories", "N/A")

        lines.append(
            f"\n  Split {i}:"
            f"\n    Distance: {distance} | Duration: {duration} | Pace: {pace}"
            f"\n    Avg HR: {avg_hr} bpm | Max HR: {max_hr} bpm"
            f"\n    Elevation Gain: {elevation_gain}m | Calories: {calories} kcal"
        )

    return "\n".join(lines)
