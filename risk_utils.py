
"""
Utility functions for Phase B risk estimation.

This module handles:
- Input validation
- Weather condition mapping
- Risk level interpretation
"""

from datetime import datetime


def extract_is_weekend(date_str):
    """
    Determine if a date is a weekend.

    Parameters:
    - date_str (str): YYYY-MM-DD

    Returns:
    - bool: True if weekend, False otherwise
    """
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    return date_obj.weekday() >= 5


def extract_is_night(hour):
    """
    Determine if an hour corresponds to nighttime.

    Parameters:
    - hour (int): 0–23

    Returns:
    - bool
    """
    if not isinstance(hour, int) or not (0 <= hour <= 23):
        raise ValueError("hour must be an integer between 0 and 23")

    return hour >= 20 or hour < 6


# VALID WEATHER CONDITIONS
VALID_WEATHER = {
    "clear",
    "rain",
    "fog",
    "snow",
    "storm"
}

# INPUT VALIDATION

def validate_inputs(is_night, weather, city=None):
    """
    Validate user inputs for risk estimation.

    Parameters:
    - is_night (bool): True if nighttime, False if daytime
    - weather (str): one of the supported weather conditions
    - city (str or None): optional city name

    Raises:
    - ValueError if inputs are invalid
    """

    if not isinstance(is_night, bool):
        raise ValueError("is_night must be a boolean (True or False).")

    if not isinstance(weather, str):
        raise ValueError("weather must be a string.")

    weather = weather.lower()

    if weather not in VALID_WEATHER:
        raise ValueError(
            f"weather must be one of {VALID_WEATHER}"
        )

    if city is not None and not isinstance(city, str):
        raise ValueError("city must be a string or None.")

    return weather




def interpret_risk(p, quantiles):
    """
    Classify risk level using data-driven thresholds.
    """
    if p < quantiles["low"]:
        return "Low"
    elif p < quantiles["moderate"]:
        return "Moderate"
    else:
        return "High"

    
def recommend_actions(is_night: bool, is_weekend: bool, weather: str, risk_level: str):
    """
    Simple rule-based recommendations (decision-support), not prediction.
    """
    actions = []

    # Base on risk level
    if risk_level == "High":
        actions += [
            "Increase road safety alerts and variable message signs.",
            "Recommend delaying non-essential travel if possible.",
            "Increase emergency response readiness (ambulance/patrol coverage).",
        ]
    elif risk_level == "Moderate":
        actions += [
            "Display caution messages and advise reduced speed.",
            "Increase monitoring on main roads and intersections.",
        ]
    else:  # Low
        actions += [
            "Maintain normal driving precautions.",
        ]

    if is_night:
        actions.append("Nighttime: improve visibility (headlights, reflective signage) and reduce speed.")
    if is_weekend:
        actions.append("Weekend: watch for higher variability in traffic behavior; increase awareness near leisure areas.")
    if weather in {"storm", "snow", "fog", "rain"}:
        actions.append(f"Weather ({weather}): increase following distance and avoid sudden braking/turns.")

    seen = set()
    actions_unique = []
    for a in actions:
        if a not in seen:
            actions_unique.append(a)
            seen.add(a)

    return actions_unique

