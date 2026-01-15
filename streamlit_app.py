import json
from pathlib import Path
import streamlit as st
import matplotlib.pyplot as plt

from phaseB.risk_model import estimate_accident_risk



BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "cities_ny.json", "r") as f:
    cities = json.load(f)



st.set_page_config(
    page_title="Traffic Accident Risk Estimator",
    layout="centered"
)


st.title("Traffic Accident Risk Estimator")

st.markdown(
    """
    This application provides **probabilistic estimates of road-traffic accident
     risk** based on historical accident data  
    *(New York State, 2021)*.

    The system is designed for **risk assessment and decision support**.
    It does **not** perform accident prediction.
    """
)



st.sidebar.header("User Inputs")

date = st.sidebar.date_input(
    "Date",
    help="Select the date of interest"
)

hour = st.sidebar.slider(
    "Hour of day",
    min_value=0,
    max_value=23,
    value=12,
    help="Select the hour (0–23)"
)

weather = st.sidebar.selectbox(
    "Weather condition",
    ["clear", "rain", "fog", "snow", "storm"],
    help="Select the prevailing weather condition"
)

city = st.sidebar.selectbox(
    "City (context only)",
    options=cities,
    help="Type to search for a city. City selection is used for context only."
)

run_button = st.sidebar.button("Run risk estimation")


if run_button:

    result = estimate_accident_risk(
        date=str(date),
        hour=hour,
        weather=weather,
        city=city
    )

    st.subheader("Risk Estimation Results")

    st.caption(
        f"Selected city: {city} — "
        "Risk estimates are based on statewide statistics."
    )

    
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Accident Probability",
            value=f"{result['severity_probability']:.3f}"
        )

    with col2:
        ci_low, ci_high = result["confidence_interval"]
        st.metric(
            label="95% Confidence Interval",
            value=f"[{ci_low:.3f}, {ci_high:.3f}]"
        )

    with col3:
        st.metric(
            label="Risk Level",
            value=result["risk_level"]
        )


    st.markdown("### Interpretation")
    st.write(result["explanation"])

    st.markdown("### Recommended Actions")
    for i, action in enumerate(result["recommended_actions"], 1):
        st.write(f"{i}. {action}")

    st.markdown("### Accident Risk Visualization")

    p = result["severity_probability"]
    ci_low, ci_high = result["confidence_interval"]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(
        ["Estimated risk"],
        [p],
        yerr=[[p - ci_low], [ci_high - p]],
        capsize=8,
        alpha=0.7
    )

    ax.set_ylabel("Probability")
    ax.set_ylim(0, max(0.3, ci_high + 0.05))
    ax.set_title("Estimated Accident Probability with 95% Confidence Interval")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    st.pyplot(fig)
