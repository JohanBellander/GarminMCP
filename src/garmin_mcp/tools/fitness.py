"""Fitness metric tools - training readiness, HRV, VO2max, race predictions, endurance score."""

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


@mcp.tool()
def get_training_readiness(date: str) -> str:
    """Get training readiness score for a date (YYYY-MM-DD).
    Returns readiness score, HRV status, sleep quality, recovery time, and training load.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_training_readiness, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No training readiness data found for {date}."

    score = data.get("score", "N/A")
    level = data.get("level", "N/A")
    sleep_score = data.get("sleepScore", "N/A")
    recovery_time = data.get("recoveryTime", "N/A")
    hrv_status = data.get("hrvStatus", "N/A")
    acute_load = data.get("acuteLoad", "N/A")

    lines = [
        f"Training Readiness for {date}:",
        f"- Score: {score}",
        f"- Level: {level}",
        f"- Sleep Score: {sleep_score}",
        f"- Recovery Time: {recovery_time} hours",
        f"- HRV Status: {hrv_status}",
        f"- Acute Training Load: {acute_load}",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_vo2max(date: str) -> str:
    """Get VO2 Max / max metrics data for a date (YYYY-MM-DD).
    Returns estimated VO2 Max for running and cycling.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_max_metrics, date)
    if not ok:
        return f"Error: {err}"

    if not data:
        return f"No VO2 Max data found for {date}."

    # Data can be a list of metrics
    entries = data if isinstance(data, list) else [data]

    lines = [f"VO2 Max / Max Metrics for {date}:"]

    for entry in entries:
        sport = entry.get("sport", "generic")
        vo2max = entry.get("generic", {}).get("vo2MaxPreciseValue") or entry.get(
            "vo2MaxPreciseValue", "N/A"
        )
        fitness_age = entry.get("generic", {}).get("fitnessAge") or entry.get(
            "fitnessAge", "N/A"
        )

        lines.append(f"\n  Sport: {sport}")
        lines.append(f"  - VO2 Max: {vo2max}")
        lines.append(f"  - Fitness Age: {fitness_age}")

    return "\n".join(lines)


@mcp.tool()
def get_training_status(date: str) -> str:
    """Get training status for a date (YYYY-MM-DD).
    Returns training load, training effect, and training status classification.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_training_status, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No training status data found for {date}."

    status = data.get("trainingStatusPhrase", "N/A")
    load = data.get("weeklyTrainingLoad", "N/A")
    load_classification = data.get("loadClassification", "N/A")
    lactate_threshold_hr = data.get("lactateThresholdHeartRate", "N/A")

    lines = [
        f"Training Status for {date}:",
        f"- Status: {status}",
        f"- Weekly Training Load: {load}",
        f"- Load Classification: {load_classification}",
        f"- Lactate Threshold HR: {lactate_threshold_hr} bpm",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_race_predictions() -> str:
    """Get race time predictions based on current fitness.
    Returns predicted times for 5K, 10K, half marathon, and marathon.
    """
    client = get_client()
    # The API requires date range and type parameters
    from datetime import date

    today = date.today().isoformat()
    ok, data, err = safe_garmin_call(client.get_race_predictions, today, today)
    if not ok:
        return f"Error: {err}"

    if not data:
        return "No race prediction data available."

    lines = ["Race Time Predictions:"]

    # Handle different response formats
    predictions = data if isinstance(data, list) else [data]

    for pred in predictions:
        race_type = pred.get("raceType", "N/A")
        time_secs = pred.get("predictedTime", 0)
        if time_secs:
            hours = int(time_secs) // 3600
            minutes = (int(time_secs) % 3600) // 60
            seconds = int(time_secs) % 60
            if hours > 0:
                time_str = f"{hours}:{minutes:02d}:{seconds:02d}"
            else:
                time_str = f"{minutes}:{seconds:02d}"
        else:
            time_str = "N/A"

        lines.append(f"- {race_type}: {time_str}")

    return "\n".join(lines)


@mcp.tool()
def get_hrv(date: str) -> str:
    """Get Heart Rate Variability (HRV) data for a date (YYYY-MM-DD).
    Returns HRV status, weekly average, and baseline.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_hrv_data, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No HRV data found for {date}."

    hrv_summary = data.get("hrvSummary", data)
    weekly_avg = hrv_summary.get("weeklyAvg", "N/A")
    last_night = hrv_summary.get("lastNight", "N/A")
    last_night_avg = hrv_summary.get("lastNightAvg", "N/A")
    last_night_5_min_high = hrv_summary.get("lastNight5MinHigh", "N/A")
    baseline = hrv_summary.get("baseline", {})
    baseline_low = baseline.get("lowUpper", "N/A") if isinstance(baseline, dict) else "N/A"
    baseline_balanced = baseline.get("balancedLow", "N/A") if isinstance(baseline, dict) else "N/A"
    status = hrv_summary.get("status", "N/A")

    lines = [
        f"HRV Data for {date}:",
        f"- Status: {status}",
        f"- Last Night Avg: {last_night_avg} ms",
        f"- Last Night 5-min High: {last_night_5_min_high} ms",
        f"- Weekly Average: {weekly_avg} ms",
        f"- Baseline Low Upper: {baseline_low} ms",
        f"- Baseline Balanced Low: {baseline_balanced} ms",
    ]

    return "\n".join(lines)


@mcp.tool()
def get_endurance_score(start_date: str, end_date: str | None = None) -> str:
    """Get endurance score for a date range (YYYY-MM-DD).
    Returns endurance score reflecting aerobic fitness over time.
    """
    client = get_client()
    end = end_date or start_date
    ok, data, err = safe_garmin_call(client.get_endurance_score, start_date, end)
    if not ok:
        return f"Error: {err}"

    if not data:
        return f"No endurance score data found from {start_date} to {end}."

    # Handle different response formats
    if isinstance(data, list):
        lines = [f"Endurance Score ({start_date} to {end}):"]
        for entry in data:
            date = entry.get("calendarDate", "N/A")
            score = entry.get("overallScore", entry.get("enduranceScore", "N/A"))
            level = entry.get("enduranceScoreLevel", "N/A")
            lines.append(f"  {date}: Score {score} ({level})")
    elif isinstance(data, dict):
        score = data.get("overallScore", data.get("enduranceScore", "N/A"))
        level = data.get("enduranceScoreLevel", "N/A")
        lines = [
            f"Endurance Score ({start_date} to {end}):",
            f"- Score: {score}",
            f"- Level: {level}",
        ]
    else:
        lines = [f"Endurance Score ({start_date} to {end}):", f"  {data}"]

    return "\n".join(lines)
