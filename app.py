import streamlit as st
import serial
import time
import re
import pandas as pd
from datetime import datetime
from io import BytesIO
import firebase_admin
from firebase_admin import credentials, db
import os
st.set_page_config(
    page_title="Smart Sensor Monitoring",
    page_icon="🌡️",
    layout="wide"
)
# Firebase connection
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase-key.json")

    firebase_admin.initialize_app(cred, {
        "databaseURL": "https://iot-temperature-monitori-6a3c9-default-rtdb.asia-southeast1.firebasedatabase.app"
    })

ref = db.reference("SensorData")
st.title("DHT11 & Ultrasonic Sensor Monitoring")
st.subheader("Live Temperature, Humidity and Distance")

if "monitoring" not in st.session_state:
    st.session_state.monitoring = False

if "ser" not in st.session_state:
    st.session_state.ser = None

if "data" not in st.session_state:
    st.session_state.data = []

port = st.text_input("Arduino COM Port", "COM3")

col1, col2 = st.columns(2)

with col1:
    if st.button("Start Monitoring"):
        try:
            if st.session_state.ser is None or not st.session_state.ser.is_open:
                st.session_state.ser = serial.Serial(
                    port, 9600, timeout=1
                )
                time.sleep(2)

            st.session_state.monitoring = True

        except Exception as e:
            st.error(f"Connection Error: {e}")

with col2:
    if st.button("Stop Monitoring"):
        st.session_state.monitoring = False

        if st.session_state.ser is not None:
            if st.session_state.ser.is_open:
                st.session_state.ser.close()
            st.session_state.ser = None

        st.rerun()

if st.session_state.monitoring:

    try:
        line = st.session_state.ser.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        match = re.search(
            r"Temperature:\s*([-+]?\d+\.?\d*)\s*C.*?"
            r"Humidity:\s*([-+]?\d+\.?\d*)\s*%.*?"
            r"Distance:\s*([-+]?\d+\.?\d*)\s*cm",
            line,
            re.IGNORECASE
        )

        if match:
            temperature = float(match.group(1))
            humidity = float(match.group(2))
            distance = float(match.group(3))

            current_time = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            st.session_state.data.append({
                "Time": current_time,
                "Temperature (C)": temperature,
                "Humidity (%)": humidity,
                "Distance (cm)": distance
            })
            # Send sensor data to Firebase
            ref.push({
                "Time": current_time,
                "Temperature": temperature,
                "Humidity": humidity,
                "Distance": distance
            })
        if st.session_state.data:

            latest = st.session_state.data[-1]

            st.divider()
            st.subheader("Live Sensor Readings")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Temperature",
                f"{latest['Temperature (C)']} °C"
            )

            c2.metric(
                "Humidity",
                f"{latest['Humidity (%)']} %"
            )

            c3.metric(
                "Distance",
                f"{latest['Distance (cm)']} cm"
            )

            df = pd.DataFrame(st.session_state.data)

            st.subheader("Sensor Data History")
            st.dataframe(df, use_container_width=True)

            st.subheader("Temperature Graph")
            st.line_chart(
                df.set_index("Time")["Temperature (C)"]
            )

            st.subheader("Humidity Graph")
            st.line_chart(
                df.set_index("Time")["Humidity (%)"]
            )

            st.subheader("Distance Graph")
            st.line_chart(
                df.set_index("Time")["Distance (cm)"]
            )

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download CSV",
                csv_data,
                "Sensor_Data.csv",
                "text/csv"
            )

            excel_buffer = BytesIO()

            df.to_excel(
                excel_buffer,
                index=False,
                engine="openpyxl"
            )

            st.download_button(
                "Download Excel",
                excel_buffer.getvalue(),
                "Sensor_Data.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        else:
            st.info("Waiting for sensor data...")

        time.sleep(1)
        st.rerun()

    except Exception as e:
        st.error(f"Sensor Error: {e}")

else:
    st.info("Click Start Monitoring to receive sensor data.")