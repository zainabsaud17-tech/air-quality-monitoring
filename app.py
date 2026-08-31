import streamlit as st
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="Air Quality Monitoring System", page_icon="🌍", layout="wide")

st.title("🌍 Air Quality Monitoring System")
st.caption("IoT-based dashboard for monitoring air quality parameters")

if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(
        columns=["Time", "PM2.5", "PM10", "CO2", "Temperature", "Humidity", "AQI", "Status"]
    )

def calculate_aqi(pm25):
    if pm25 <= 30:
        return int(pm25 * 1.5)
    elif pm25 <= 60:
        return int(45 + (pm25 - 30) * 1.5)
    elif pm25 <= 90:
        return int(90 + (pm25 - 60) * 1.5)
    else:
        return int(min(500, 135 + (pm25 - 90) * 2))

def status_from_aqi(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    return "Very Unhealthy"

st.sidebar.header("Sensor Controls")
mode = st.sidebar.radio("Data source", ["Simulated IoT Sensor", "Manual Input"])

if mode == "Manual Input":
    pm25 = st.sidebar.number_input("PM2.5 (µg/m³)", 0.0, 500.0, 35.0)
    pm10 = st.sidebar.number_input("PM10 (µg/m³)", 0.0, 600.0, 55.0)
    co2 = st.sidebar.number_input("CO₂ (ppm)", 300.0, 5000.0, 700.0)
    temperature = st.sidebar.number_input("Temperature (°C)", -10.0, 60.0, 28.0)
    humidity = st.sidebar.number_input("Humidity (%)", 0.0, 100.0, 60.0)
else:
    if st.sidebar.button("Generate New Sensor Reading", use_container_width=True):
        st.rerun()
    pm25 = random.uniform(10, 130)
    pm10 = random.uniform(20, 180)
    co2 = random.uniform(450, 1600)
    temperature = random.uniform(22, 36)
    humidity = random.uniform(40, 85)

aqi = calculate_aqi(pm25)
status = status_from_aqi(aqi)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("PM2.5", f"{pm25:.1f} µg/m³")
c2.metric("PM10", f"{pm10:.1f} µg/m³")
c3.metric("CO₂", f"{co2:.0f} ppm")
c4.metric("AQI", aqi)
c5.metric("Status", status)

c6, c7 = st.columns(2)
c6.metric("Temperature", f"{temperature:.1f} °C")
c7.metric("Humidity", f"{humidity:.1f} %")

if st.button("📡 Record Current Reading", type="primary"):
    row = pd.DataFrame([{
        "Time": datetime.now().strftime("%H:%M:%S"),
        "PM2.5": round(pm25, 1),
        "PM10": round(pm10, 1),
        "CO2": round(co2),
        "Temperature": round(temperature, 1),
        "Humidity": round(humidity, 1),
        "AQI": aqi,
        "Status": status
    }])
    st.session_state.data = pd.concat([st.session_state.data, row], ignore_index=True)
    st.success("Sensor reading recorded successfully.")

st.subheader("📊 Current Air Quality")
chart_df = pd.DataFrame({
    "Parameter": ["PM2.5", "PM10", "CO₂ (scaled)"],
    "Value": [pm25, pm10, co2 / 10]
}).set_index("Parameter")
st.bar_chart(chart_df)

st.subheader("📈 Recorded Sensor Data")
if not st.session_state.data.empty:
    st.dataframe(st.session_state.data, use_container_width=True)
    if len(st.session_state.data) > 1:
        st.line_chart(st.session_state.data.set_index("Time")[["PM2.5", "PM10", "AQI"]])
else:
    st.info("Click 'Record Current Reading' to save readings for the live demonstration.")

st.subheader("🔧 How the IoT System Works")
st.markdown("""
**Air Quality Sensors → IoT Device → Internet/MQTT → Python Processing → Dashboard → User**

In this academic prototype, the sensor readings are simulated so that the complete IoT monitoring workflow can be demonstrated without physical hardware.

In a real implementation, sensors can be connected to an ESP32 or NodeMCU and the readings can be sent to the web application through an IoT communication protocol such as MQTT.
""")

st.info("Educational prototype: the AQI calculation used here is simplified for demonstration and is not intended for official environmental reporting.")
