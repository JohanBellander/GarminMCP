"""Device information tools."""

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


@mcp.tool()
def get_devices() -> str:
    """Get information about connected Garmin devices.
    Returns device names, models, firmware versions, and last sync times.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_devices)
    if not ok:
        return f"Error: {err}"

    if not data:
        return "No Garmin devices found."

    lines = [f"Connected Garmin Devices ({len(data)}):"]

    for i, device in enumerate(data, 1):
        name = device.get("displayName", "Unknown")
        model = device.get("deviceTypeName", "N/A")
        firmware = device.get("softwareVersion", "N/A")
        last_sync = device.get("lastSyncTime", "N/A")
        battery_level = device.get("batteryLevel", "N/A")
        device_id = device.get("deviceId", "N/A")

        lines.append(
            f"\n{i}. {name}"
            f"\n   Model: {model}"
            f"\n   Firmware: {firmware}"
            f"\n   Last Sync: {last_sync}"
            f"\n   Battery: {battery_level}%"
            f"\n   Device ID: {device_id}"
        )

    return "\n".join(lines)


@mcp.tool()
def get_daily_steps(start_date: str, end_date: str) -> str:
    """Get daily step counts for a date range (YYYY-MM-DD).
    Returns step count per day, useful for trend analysis.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_daily_steps, start_date, end_date)
    if not ok:
        return f"Error: {err}"

    if not data:
        return f"No step data found from {start_date} to {end_date}."

    entries = data if isinstance(data, list) else [data]

    lines = [f"Daily Steps ({start_date} to {end_date}):"]
    total_steps = 0

    for entry in entries:
        date = entry.get("calendarDate", "N/A")
        steps = entry.get("totalSteps", 0) or 0
        goal = entry.get("stepGoal", 0) or 0
        total_steps += steps
        pct = round((steps / goal) * 100) if goal else 0
        lines.append(f"  {date}: {steps:,} steps ({pct}% of {goal:,} goal)")

    if len(entries) > 1:
        avg_steps = total_steps // len(entries)
        lines.append(f"\n  Total: {total_steps:,} steps")
        lines.append(f"  Daily Average: {avg_steps:,} steps")

    return "\n".join(lines)


@mcp.tool()
def get_personal_records() -> str:
    """Get personal records (PRs) across all activities.
    Returns fastest times, longest distances, and other personal bests.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_personal_record)
    if not ok:
        return f"Error: {err}"

    if not data:
        return "No personal records found."

    records = data if isinstance(data, list) else [data]

    lines = ["Personal Records:"]

    for record in records:
        pr_type = record.get("prTypePhraseKey", record.get("typeKey", "N/A"))
        value = record.get("value", "N/A")
        activity_name = record.get("activityName", "N/A")
        date = record.get("prStartTimeLocal", "N/A")

        lines.append(
            f"\n  {pr_type}:"
            f"\n    Value: {value}"
            f"\n    Activity: {activity_name}"
            f"\n    Date: {date}"
        )

    return "\n".join(lines)


@mcp.tool()
def get_respiration(date: str) -> str:
    """Get respiration/breathing rate data for a date (YYYY-MM-DD).
    Returns breathing rate throughout the day.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_respiration_data, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No respiration data found for {date}."

    avg_waking = data.get("avgWakingRespirationValue", "N/A")
    highest = data.get("highestRespirationValue", "N/A")
    lowest = data.get("lowestRespirationValue", "N/A")
    avg_sleeping = data.get("avgSleepRespirationValue", "N/A")

    lines = [
        f"Respiration Data for {date}:",
        f"- Avg Waking Rate: {avg_waking} breaths/min",
        f"- Avg Sleeping Rate: {avg_sleeping} breaths/min",
        f"- Highest Rate: {highest} breaths/min",
        f"- Lowest Rate: {lowest} breaths/min",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_spo2(date: str) -> str:
    """Get SpO2 (blood oxygen) data for a date (YYYY-MM-DD).
    Returns blood oxygen saturation readings.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_spo2_data, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No SpO2 data found for {date}."

    avg_spo2 = data.get("averageSpO2", "N/A")
    lowest_spo2 = data.get("lowestSpO2", "N/A")
    latest_spo2 = data.get("latestSpO2", "N/A")
    avg_sleep_spo2 = data.get("averageSleepSpO2", "N/A")

    lines = [
        f"SpO2 Data for {date}:",
        f"- Average SpO2: {avg_spo2}%",
        f"- Lowest SpO2: {lowest_spo2}%",
        f"- Latest SpO2: {latest_spo2}%",
        f"- Average Sleep SpO2: {avg_sleep_spo2}%",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_goals() -> str:
    """Get active fitness goals.
    Returns current goals for steps, distance, calories, etc. and progress toward each.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_goals, "active")
    if not ok:
        return f"Error: {err}"

    if not data:
        return "No active goals found."

    goals = data if isinstance(data, list) else [data]

    lines = [f"Active Goals ({len(goals)}):"]

    for i, goal in enumerate(goals, 1):
        goal_type = goal.get("goalType", "N/A")
        goal_value = goal.get("targetValue", "N/A")
        current_value = goal.get("currentValue", "N/A")
        start_date = goal.get("startDate", "N/A")
        end_date = goal.get("endDate", "N/A")

        lines.append(
            f"\n{i}. {goal_type}"
            f"\n   Target: {goal_value}"
            f"\n   Current: {current_value}"
            f"\n   Period: {start_date} to {end_date}"
        )

    return "\n".join(lines)
