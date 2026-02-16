import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime

# Configuration
LOG_FILE = "honeypot_logs.json"

st.set_page_config(
    page_title="Honeypot Live Dashboard",
    page_icon="🦆",
    layout="wide",
)

# Custom CSS
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0rem;
        }
        .stMetric {
            background-color: #262730;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }
    </style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=5)  # Refresh every 5 seconds
def load_data():
    data = []
    try:
        with open(LOG_FILE, "r") as f:
            for line in f:
                if line.strip():
                    try:
                        record = json.loads(line)
                        record["timestamp"] = datetime.fromisoformat(record["timestamp"])
                        data.append(record)
                    except json.JSONDecodeError:
                        continue
    except FileNotFoundError:
        return pd.DataFrame()
    
    if not data:
        return pd.DataFrame()
        
    df = pd.DataFrame(data)
    return df

def main():
    st.title("Honeypot Threat Monitor")
    
    placeholder = st.empty()
    
    while True:
        df = load_data()
        
        with placeholder.container():
            if df.empty:
                st.warning("No data found. Waiting for attacks...")
            else:
                # Top Metrics
                total_attacks = len(df)
                unique_ips = df["remote_ip"].nunique()
                top_port = df["port"].mode()[0] if not df.empty else "N/A"
                
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Attacks", total_attacks, delta_color="inverse")
                c2.metric("Unique Attackers", unique_ips)
                c3.metric("Most Targeted Port", int(top_port))
                
                # Charts
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Attacks by Port")
                    port_counts = df["port"].value_counts().reset_index()
                    port_counts.columns = ["Port", "Count"]
                    fig_port = px.bar(port_counts, x="Port", y="Count", color="Count",
                                    color_continuous_scale="Reds")
                    st.plotly_chart(fig_port, use_container_width=True)
                    
                with col2:
                    st.subheader("Attacks by Intensity (Timeline)")
                    # Group by minute
                    df["minute"] = df["timestamp"].dt.floor("min")
                    timeline = df.groupby("minute").size().reset_index(name="Attacks")
                    fig_time = px.line(timeline, x="minute", y="Attacks", markers=True)
                    st.plotly_chart(fig_time, use_container_width=True)

                # Recent Logs Table
                st.subheader("Live Attack Feed")
                st.dataframe(
                    df.sort_values("timestamp", ascending=False)[["timestamp", "remote_ip", "port", "data"]].head(10),
                    use_container_width=True
                )
        
        time.sleep(2) # Refresh rate

if __name__ == "__main__":
    main()
