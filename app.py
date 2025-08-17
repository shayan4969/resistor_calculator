import streamlit as st
import pandas as pd
import graphviz

# -----------------------------
# Helper functions
# -----------------------------
def suggest_power_rating(P):
    if P <= 0.125: return "0.125 W"
    elif P <= 0.25: return "0.25 W"
    elif P <= 0.5: return "0.5 W"
    else: return "1 W or higher"

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Pull-Up / Pull-Down Resistor Tool", page_icon="🔌", layout="centered")
st.title("Pull-Up / Pull-Down Resistor Calculator")

st.markdown("""
Calculates safe resistor, power dissipation, and optionally adjusts resistor for temperature and tolerance.
""")

# -----------------------------
# User Inputs
Vcc = st.number_input("Supply Voltage (Vcc) in Volts", value=5.0, step=0.1)
I_logic = st.number_input("Desired Logic Input Current (mA)", value=1.0, step=0.1)
signal_type = st.selectbox("Signal Type", ["Active-High", "Active-Low"])
open_drain = st.checkbox("Open-Drain / Open-Collector Output")
gpio_max_current = st.number_input("Max GPIO Current (mA)", value=20.0, step=0.1)

# Optional inputs
st.markdown("### Optional Parameters (Leave blank or 0 to skip adjustment)")
temp_coeff = st.number_input("Temperature Coefficient (ppm/°C)", value=0.0, step=1.0)
temp_delta = st.number_input("Temperature Variation (°C)", value=0.0, step=1.0)
tolerance = st.number_input("Resistor Tolerance (%)", value=0.0, step=1.0)

# -----------------------------
# Execute button
if st.button("Execute Calculation"):

    # Determine resistor type
    if open_drain:
        resistor_type = "Pull-Up"
    else:
        resistor_type = "Pull-Down" if signal_type == "Active-High" else "Pull-Up"

    # Safe current limited to GPIO max
    I_amp = min(I_logic, gpio_max_current)/1000
    R_safe = Vcc / I_amp

    # Power dissipation
    P_diss = (I_amp**2)*R_safe
    power_rating = suggest_power_rating(P_diss)

    # Temperature & tolerance adjustment (optional)
    if temp_coeff != 0 or temp_delta != 0 or tolerance != 0:
        R_actual = R_safe*(1 + temp_coeff*1e-6*temp_delta)*(1 + tolerance/100)
        temp_note = "Applied"
    else:
        R_actual = R_safe
        temp_note = "Skipped"

    # GPIO safety
    gpio_safe = "Yes" if I_logic <= gpio_max_current else "No ⚠"

    # Prepare results table
    data = {
        "Parameter": [
            "Resistor Type",
            "Calculated Resistor (Ω)",
            "Power Dissipation (W)",
            "Recommended Power Rating",
            "Adjusted Resistor for Temp & Tolerance (Ω)",
            "Temperature/Tolerance Adjustment",
            "GPIO Current Safe"
        ],
        "Value": [
            resistor_type,
            round(R_safe,2),
            round(P_diss,4),
            power_rating,
            round(R_actual,2),
            temp_note,
            gpio_safe
        ]
    }

    df = pd.DataFrame(data)
    st.table(df)

    # -----------------------------
    # Interactive circuit visualization
    dot = graphviz.Digraph()
    dot.node('Vcc','Vcc')
    dot.node('GND','GND')
    dot.node('R', f'{round(R_safe,2)} Ω')
    dot.node('Input','Input Pin')
    if resistor_type == "Pull-Up":
        dot.edge('Vcc','R')
        dot.edge('R','Input')
        dot.edge('Input','GND', label='Switch')
    else:
        dot.edge('Vcc','Input', label='Switch')
        dot.edge('Input','R')
        dot.edge('R','GND')
    st.graphviz_chart(dot)
