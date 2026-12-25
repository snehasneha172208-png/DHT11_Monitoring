import streamlit as st
import pandas as pd
from io import BytesIO
import os

st.set_page_config(
    page_title="DHT11 Sensor Dashboard",
    page_icon="🌡️",
    layout="wide"
)

st.title("DHT11 Sensor Monitoring Dashboard")
st.subheader("Stored Temperature and Humidity Data")

file_path = "DHT11_Live_Data.xlsx"

if os.path.exists(file_path):
    df = pd.read_excel(file_path)

    df.columns = df.columns.str.strip()

    if "Time" in df.columns and "Temperature" in df.columns and "Humidity" in df.columns:

        df = df[["Time", "Temperature", "Humidity"]].dropna()

        st.success("Stored sensor data loaded successfully!")

        latest = df.iloc[-1]

        col1, col2 = st.columns(2)

        col1.metric("Temperature", f"{latest['Temperature']} °C")
        col2.metric("Humidity", f"{latest['Humidity']} %")

        st.subheader("Temperature Graph")
        st.line_chart(df.set_index("Time")["Temperature"])

        st.subheader("Humidity Graph")
        st.line_chart(df.set_index("Time")["Humidity"])

        st.subheader("Complete Sensor Data")
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download CSV",
            df.to_csv(index=False).encode("utf-8"),
            "Sensor_Data.csv",
            "text/csv"
        )

        excel_buffer = BytesIO()
        df.to_excel(excel_buffer, index=False)

        st.download_button(
            "Download Excel",
            excel_buffer.getvalue(),
            "Sensor_Data.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    else:
        st.error("Excel column names do not match.")

else:
    st.error("Excel file not found in project folder.")