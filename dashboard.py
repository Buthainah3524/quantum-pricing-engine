import streamlit as st
import pandas as pd
import time
import os

st.set_page_config(page_title="Quantum Pricing Live Feed", layout="wide")

st.title("🚀 Quantum Pricing Real-Time Dashboard")

csv_file = 'live_pricing.csv'
placeholder = st.empty()

# Sidebar for Filters and Monitoring
st.sidebar.header("🛡️ System Monitoring")
refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 1, 5, 1)

while True:
    if os.path.exists(csv_file):
        try:
            df = pd.read_csv(csv_file)
            
            # Data Quality Metrics
            valid_count = len(df[df['Quality_Status'] == 'Valid'])
            invalid_count = len(df[df['Quality_Status'] != 'Valid'])
            
            with placeholder.container():
                # Top Row: KPI Metrics
                col1, col2, col3, col4 = st.columns(4)
                
                avg_price = df['Market_Price'].mean()
                latest_price = df['Market_Price'].iloc[-1]
                suggested = df['Suggested_Price'].iloc[-1]

                col1.metric("Avg Market Price", f"${avg_price:.2f}")
                col2.metric("Latest Price", f"${latest_price}", delta=f"{latest_price - avg_price:.2f}")
                col3.metric("AI Prediction", f"${suggested}")
                col4.metric("Quality Alerts", invalid_count, delta="Issues", delta_color="inverse" if invalid_count > 0 else "normal")

                # Middle Row: Charts
                st.subheader("📈 Real-Time Price Analysis (Market vs AI)")
                # Display last 50 data points for better visibility
                chart_data = df.tail(50).set_index('Timestamp')[['Market_Price', 'Suggested_Price']]
                st.line_chart(chart_data)
                
                # Bottom Row: Data Logs
                st.subheader("📋 Recent Transaction Logs")
                st.dataframe(df.tail(10), use_container_width=True)
                
                # Sidebar System Health
                st.sidebar.write(f"✅ Total Records: {len(df)}")
                st.sidebar.write(f"🟢 Valid Stream: {valid_count}")
                st.sidebar.progress(valid_count / len(df) if len(df) > 0 else 0)
                
        except Exception as e:
            # Silently wait if file is being written to by the processor
            pass
    else:
        st.error("Looking for 'live_pricing.csv'... Please ensure the AI Processor is running.")
        
    time.sleep(refresh_rate)