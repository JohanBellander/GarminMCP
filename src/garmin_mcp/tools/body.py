"""Body composition, weight, and hydration tools."""

from garmin_mcp.auth import get_client, safe_garmin_call
from garmin_mcp.server import mcp


@mcp.tool()
def get_weight(start_date: str, end_date: str | None = None) -> str:
    """Get weight/weigh-in data for a date range (YYYY-MM-DD).
    Returns weight measurements, BMI, body fat percentage if available.
    """
    client = get_client()
    end = end_date or start_date
    ok, data, err = safe_garmin_call(client.get_weigh_ins, start_date, end)
    if not ok:
        return f"Error: {err}"

    weigh_ins = data.get("dateWeightList", []) if isinstance(data, dict) else []
    if not weigh_ins:
        return f"No weight data found from {start_date} to {end}."

    lines = [f"Weight Data ({start_date} to {end}):"]

    for entry in weigh_ins:
        date = entry.get("calendarDate", "N/A")
        weight_grams = entry.get("weight", 0)
        weight_kg = round(weight_grams / 1000, 1) if weight_grams else "N/A"
        bmi = round(entry.get("bmi", 0), 1) if entry.get("bmi") else "N/A"
        body_fat = (
            round(entry.get("bodyFat", 0), 1) if entry.get("bodyFat") else "N/A"
        )

        lines.append(
            f"\n  {date}: {weight_kg} kg | BMI: {bmi} | Body Fat: {body_fat}%"
        )

    return "\n".join(lines)


@mcp.tool()
def get_body_composition(start_date: str, end_date: str | None = None) -> str:
    """Get body composition data for a date range (YYYY-MM-DD).
    Returns weight, body fat %, muscle mass, bone mass, body water %.
    """
    client = get_client()
    end = end_date or start_date
    ok, data, err = safe_garmin_call(client.get_body_composition, start_date, end)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No body composition data found from {start_date} to {end}."

    # Try to extract the summary/latest data
    weight = data.get("weight")
    weight_kg = round(weight / 1000, 1) if weight else "N/A"
    bmi = round(data.get("bmi", 0), 1) if data.get("bmi") else "N/A"
    body_fat = (
        round(data.get("bodyFat", 0), 1) if data.get("bodyFat") else "N/A"
    )
    muscle_mass = data.get("muscleMass")
    muscle_kg = round(muscle_mass / 1000, 1) if muscle_mass else "N/A"
    bone_mass = data.get("boneMass")
    bone_kg = round(bone_mass / 1000, 1) if bone_mass else "N/A"
    body_water = (
        round(data.get("bodyWater", 0), 1) if data.get("bodyWater") else "N/A"
    )

    lines = [
        f"Body Composition ({start_date} to {end}):",
        f"- Weight: {weight_kg} kg",
        f"- BMI: {bmi}",
        f"- Body Fat: {body_fat}%",
        f"- Muscle Mass: {muscle_kg} kg",
        f"- Bone Mass: {bone_kg} kg",
        f"- Body Water: {body_water}%",
    ]

    # Include daily entries if available
    daily_records = data.get("dateWeightList", [])
    if daily_records and len(daily_records) > 1:
        lines.append(f"\nDaily Records ({len(daily_records)} entries):")
        for entry in daily_records:
            date = entry.get("calendarDate", "N/A")
            w = entry.get("weight")
            w_kg = round(w / 1000, 1) if w else "N/A"
            lines.append(f"  {date}: {w_kg} kg")

    return "\n".join(lines)


@mcp.tool()
def get_hydration(date: str) -> str:
    """Get hydration data for a date (YYYY-MM-DD).
    Returns water intake in ml and progress toward daily goal.
    """
    client = get_client()
    ok, data, err = safe_garmin_call(client.get_hydration_data, date)
    if not ok:
        return f"Error: {err}"

    if not data or not isinstance(data, dict):
        return f"No hydration data found for {date}."

    intake_ml = data.get("valueInML", 0) or 0
    goal_ml = data.get("goalInML", 0) or 0
    pct = round((intake_ml / goal_ml) * 100) if goal_ml else 0

    lines = [
        f"Hydration Data for {date}:",
        f"- Water Intake: {intake_ml} ml ({intake_ml / 1000:.1f} L)",
        f"- Daily Goal: {goal_ml} ml ({goal_ml / 1000:.1f} L)",
        f"- Progress: {pct}% of goal",
    ]

    return "\n".join(lines)
