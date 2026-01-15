
"""
This module loads statistical results computed in Phase A
and provides user-facing accident severity risk estimates.

IMPORTANT:
- No data loading
- No re-estimation
- Only consumption of Phase A outputs
"""

import json
from pathlib import Path

from phaseB.risk_utils import (
    validate_inputs,
    interpret_risk,
    extract_is_weekend,
    extract_is_night,
    recommend_actions
)


BASE_DIR = Path(__file__).resolve().parent.parent
PHASE_A_RESULTS_PATH = BASE_DIR / "phaseA_results.json"

if not PHASE_A_RESULTS_PATH.exists():
    raise FileNotFoundError(
        "phaseA_results.json not found. "
        "Make sure Phase A has been executed and results exported."
    )

with open(PHASE_A_RESULTS_PATH, "r") as f:
    PHASE_A_PROBABILITIES = json.load(f)


# MAIN RISK ESTIMATION FUNCTION

def estimate_accident_risk(date, hour, weather, city=None):
    """
    Estimate accident severity risk based on user-defined conditions.

    Parameters
    ----------
    date : str
        Date in YYYY-MM-DD format.
    hour : int
        Hour of the day (0–23).
    weather : str
        One of: clear, rain, fog, snow, storm.
    city : str or None
        Optional city (reserved for future extension).

    Returns
    -------
    dict
        {
          "severity_probability": float,
          "confidence_interval": (float, float),
          "risk_level": str,
          "explanation": str
        }
    """

    is_weekend = extract_is_weekend(date)
    is_night = extract_is_night(hour)

    weather = validate_inputs(is_night, weather, city)

    
    time_key = "night" if is_night else "day"
    day_type_key = "weekend" if is_weekend else "weekday"

    time_data = PHASE_A_PROBABILITIES[time_key]
    day_type_data = PHASE_A_PROBABILITIES[day_type_key]
    weather_data = PHASE_A_PROBABILITIES[weather]

    
    severity_prob = max(
        time_data["p"],
        day_type_data["p"],
        weather_data["p"]
    )

    ci_lower = max(
        time_data["ci"][0],
        day_type_data["ci"][0],
        weather_data["ci"][0]
    )

    ci_upper = max(
        time_data["ci"][1],
        day_type_data["ci"][1],
        weather_data["ci"][1]
    )

    
    quantiles = PHASE_A_PROBABILITIES["risk_quantiles"]
    risk_level = interpret_risk(severity_prob, quantiles)

    actions = recommend_actions(is_night=is_night, is_weekend=is_weekend, weather=weather, risk_level=risk_level)

    explanation = (
        f"The estimated accident risk is driven by "
        f"{'nighttime' if is_night else 'daytime'} conditions, "
        f"{'weekend' if is_weekend else 'weekday'} traffic patterns, "
        f"and {weather} weather."
    )

    return {
        "severity_probability": round(severity_prob, 3),
        "confidence_interval": (round(ci_lower, 3), round(ci_upper, 3)),
        "risk_level": risk_level,
        "explanation": explanation,
        "recommended_actions": actions
    }




print("Loaded Phase A keys:", PHASE_A_PROBABILITIES.keys())
