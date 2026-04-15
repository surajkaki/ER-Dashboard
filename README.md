# ER Command Center — Live Hospital Operations Dashboard

Real-time hospital operations dashboard built with Streamlit.
Simulates live ER patient arrivals and shows weather-driven admission spike warnings.

## Features
- Live patient feed — new arrivals simulated every 30 seconds
- ER occupancy, average wait times, critical triage alerts
- Weather panel — extreme weather triggers admission spike warnings for 5 Indian cities
- War Room dark UI — auto-refreshes every 10 seconds, no manual reload needed
- No API key required — fully simulated data

## Run Locally
pip install -r requirements.txt
streamlit run app.py

## Deploy
Push to GitHub and connect to Streamlit Community Cloud.
Set main file to: app.py
