import pandas as pd
import folium
from folium.plugins import MarkerCluster
import time

csv_file = "live_ais_stream.csv"

def detect_and_plot():
    try:
        df = pd.read_csv(csv_file)
    except:
        print("Waiting for data...")
        return

    if len(df) < 2:
        print("Not enough data yet.")
        return

    df = df[['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus']].dropna()
    df = df.sort_values(by='timestamp')
    alerts = []
    locations = []

    for i in range(1, len(df)):
        prev = df.iloc[i - 1]
        curr = df.iloc[i]

        lat, lon = curr['latitude'], curr['longitude']

        # Zigzag detection
        heading_change = abs(curr['heading'] - prev['heading'])
        if heading_change > 45:
            msg = f"[ZIG-ZAG] {curr['timestamp']} Heading changed by {heading_change:.1f}°"
            alerts.append(msg)
            locations.append((lat, lon, msg))

        # Drift detection
        lat_diff = abs(curr['latitude'] - prev['latitude'])
        lon_diff = abs(curr['longitude'] - prev['longitude'])
        dist = (lat_diff**2 + lon_diff**2)**0.5
        if curr['sog'] < 1 and dist > 0.001:
            msg = f"[DRIFT] {curr['timestamp']} Drifted at low speed"
            alerts.append(msg)
            locations.append((lat, lon, msg))

    # Draw map
    m = folium.Map(location=[8.5, 74.5], zoom_start=6)
    cluster = MarkerCluster().add_to(m)

    for lat, lon, text in locations:
        folium.Marker(
            location=[lat, lon],
            popup=text,
            icon=folium.Icon(color='red')
        ).add_to(cluster)

    m.save("ship_anomaly_map.html")
    print(f"🚨 {len(alerts)} anomalies detected and map updated.")

# Continuous Monitoring
print("🔁 Starting ship monitor...")
while True:
    detect_and_plot()
    time.sleep(10)
 