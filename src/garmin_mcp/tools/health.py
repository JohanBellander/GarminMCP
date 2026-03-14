"""Core health data tools - daily summary, heart rate, sleep, stress, body battery."""

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


@mcp.tool()
def get_daily_summary(date: str) -> str:
    """Get daily activity summary for a date (YYYY-MM-DD).
    Returns steps, distance, calories, floors climbed, active minutes, and more.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_user_summary, date)
    if not ok:
        return f"Error: {err}"

    steps = data.get("totalSteps", 0)
    distance_km = round(data.get("totalDistanceMeters", 0) / 1000, 2)
    calories = data.get("totalKilocalories", 0)
    active_calories = data.get("activeKilocalories", 0)
    floors = data.get("floorsClimbed", 0)
    floors_goal = data.get("dailyFloorGoal", 0)
    active_sec = data.get("activeTimeInSeconds", 0) or 0
    active_min = active_sec // 60
    goal = data.get("dailyStepGoal", 0)
    pct = round((steps / goal) * 100) if goal else 0
    moderate_min = data.get("moderateIntensityMinutes", 0) or 0
    vigorous_min = data.get("vigorousIntensityMinutes", 0) or 0
    intensity_goal = data.get("intensityMinutesGoal", 0) or 0

    lines = [
        f"Daily Summary for {date}:",
        f"- Steps: {steps:,} / {goal:,} ({pct}% of goal)",
        f"- Distance: {distance_km} km",
        f"- Calories: {calories:,} kcal (active: {active_calories:,} kcal)",
        f"- Floors Climbed: {floors} / {floors_goal}",
        f"- Active Minutes: {active_min}",
        f"- Intensity Minutes: {moderate_min} moderate + {vigorous_min} vigorous (goal: {intensity_goal})",
    ]
    return "\n".join(lines)


@mcp.tool()
def get_heart_rate(date: str) -> str:
    """Get heart rate data for a date (YYYY-MM-DD).
    Returns resting heart rate, min/max HR, and heart rate zones.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_heart_rates, date)
    if not ok:
        return f"Error: {err}"

    resting_hr = data.get("restingHeartRate", "N/A")
    min_hr = data.get("minHeartRate", "N/A")
    max_hr = data.get("maxHeartRate", "N/A")

    lines = [
        f"Heart Rate Data for {date}:",
        f"- Resting HR: {resting_hr} bpm",
        f"- Min HR: {min_hr} bpm",
        f"- Max HR: {max_hr} bpm",
    ]

    zones = data.get("heartRateZones")
    if zones:
        lines.append("- Heart Rate Zones:")
        for zone in zones:
            zone_num = zone.get("zoneNumber", "?")
            zone_low = zone.get("zoneLowBoundary", "?")
            zone_high = zone.get("zoneHighBoundary", "?")
            seconds_in = zone.get("secsInZone", 0) or 0
            mins_in = seconds_in // 60
            lines.append(f"  Zone {zone_num} ({zone_low}-{zone_high} bpm): {mins_in} min")

    return "\n".join(lines)


@mcp.tool()
def get_sleep(date: str) -> str:
    """Get sleep data for a date (YYYY-MM-DD).
    Returns sleep duration, sleep stages (deep, light, REM, awake), sleep score.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_sleep_data, date)
    if not ok:
        return f"Error: {err}"

    daily_sleep = data.get("dailySleepDTO", {})
    sleep_start = daily_sleep.get("sleepStartTimestampLocal", "N/A")
    sleep_end = daily_sleep.get("sleepEndTimestampLocal", "N/A")

    total_sec = daily_sleep.get("sleepTimeSeconds", 0) or 0
    total_hours = total_sec // 3600
    total_mins = (total_sec % 3600) // 60

    deep_sec = daily_sleep.get("deepSleepSeconds", 0) or 0
    light_sec = daily_sleep.get("lightSleepSeconds", 0) or 0
    rem_sec = daily_sleep.get("remSleepSeconds", 0) or 0
    awake_sec = daily_sleep.get("awakeSleepSeconds", 0) or 0

    sleep_scores = data.get("sleepScores", {})
    overall_score = sleep_scores.get("totalScore", {}).get("value", "N/A")
    quality_score = sleep_scores.get("qualityScore", {}).get("value", "N/A")
    duration_score = sleep_scores.get("durationScore", {}).get("value", "N/A")

    lines = [
        f"Sleep Data for {date}:",
        f"- Total Sleep: {total_hours}h {total_mins}m",
        f"- Deep Sleep: {deep_sec // 3600}h {(deep_sec % 3600) // 60}m",
        f"- Light Sleep: {light_sec // 3600}h {(light_sec % 3600) // 60}m",
        f"- REM Sleep: {rem_sec // 3600}h {(rem_sec % 3600) // 60}m",
        f"- Awake: {awake_sec // 3600}h {(awake_sec % 3600) // 60}m",
        f"- Sleep Score: {overall_score} (quality: {quality_score}, duration: {duration_score})",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_stress(date: str) -> str:
    """Get all-day stress data for a date (YYYY-MM-DD).
    Returns stress levels throughout the day, average stress, and stress duration breakdown.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_all_day_stress, date)
    if not ok:
        return f"Error: {err}"

    summary = data if isinstance(data, dict) else {}
    avg_stress = summary.get("overallStressLevel", "N/A")
    max_stress = summary.get("maxStressLevel", "N/A")

    rest_sec = summary.get("restStressDuration", 0) or 0
    low_sec = summary.get("lowStressDuration", 0) or 0
    medium_sec = summary.get("mediumStressDuration", 0) or 0
    high_sec = summary.get("highStressDuration", 0) or 0

    lines = [
        f"Stress Data for {date}:",
        f"- Average Stress Level: {avg_stress}",
        f"- Max Stress Level: {max_stress}",
        f"- Rest/Low Duration: {rest_sec // 60} min",
        f"- Low Stress Duration: {low_sec // 60} min",
        f"- Medium Stress Duration: {medium_sec // 60} min",
        f"- High Stress Duration: {high_sec // 60} min",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_body_battery(date: str) -> str:
    """Get body battery data for a date (YYYY-MM-DD).
    Returns body battery levels showing energy reserves throughout the day.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_body_battery, date, date)
    if not ok:
        return f"Error: {err}"

    # Body battery returns a list of events/readings
    if isinstance(data, list) and len(data) > 0:
        # Find the day's entry
        day_data = data[0] if data else {}
        charged = day_data.get("bodyBatteryChargedValue", "N/A")
        drained = day_data.get("bodyBatteryDrainedValue", "N/A")
        highest = day_data.get("bodyBatteryHighestValue", "N/A")
        lowest = day_data.get("bodyBatteryLowestValue", "N/A")

        lines = [
            f"Body Battery for {date}:",
            f"- Highest: {highest}",
            f"- Lowest: {lowest}",
            f"- Charged: +{charged}",
            f"- Drained: -{drained}",
        ]
    elif isinstance(data, dict):
        charged = data.get("bodyBatteryChargedValue", "N/A")
        drained = data.get("bodyBatteryDrainedValue", "N/A")
        highest = data.get("bodyBatteryHighestValue", "N/A")
        lowest = data.get("bodyBatteryLowestValue", "N/A")

        lines = [
            f"Body Battery for {date}:",
            f"- Highest: {highest}",
            f"- Lowest: {lowest}",
            f"- Charged: +{charged}",
            f"- Drained: -{drained}",
        ]
    else:
        lines = [f"Body Battery for {date}:", "- No body battery data available."]

    return "\n".join(lines)
