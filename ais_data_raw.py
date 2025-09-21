import pandas as pd
import folium
from folium.plugins import MarkerCluster

# Load the simulated AIS data
df = pd.read_csv("simulated_ais_data.csv")
df.columns = df.columns.str.strip()

# Clean and sort
df = df[['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus']].dropna()
df = df.sort_values(by=['mmsi', 'timestamp'])

alerts = []
locations = []

# Detect anomalies
for mmsi, group in df.groupby('mmsi'):
    group = group.reset_index(drop=True)
    for i in range(1, len(group)):
        prev = group.loc[i - 1]
        curr = group.loc[i]

        lat, lon = curr['latitude'], curr['longitude']

        # Zig-zag detection
        heading_change = abs(curr['heading'] - prev['heading'])
        if heading_change > 45:
            msg = f"[ZIG-ZAG] Ship {mmsi}: Heading changed by {heading_change:.1f}° at {curr['timestamp']}"
            alerts.append(msg)
            locations.append((lat, lon, msg))

        # Drift detection
        lat_diff = abs(curr['latitude'] - prev['latitude'])
        lon_diff = abs(curr['longitude'] - prev['longitude'])
        distance_moved = (lat_diff**2 + lon_diff**2)**0.5
        if curr['sog'] < 1 and distance_moved > 0.001:
            msg = f"[DRIFT] Ship {mmsi}: Drifted at low speed at {curr['timestamp']}"
            alerts.append(msg)
            locations.append((lat, lon, msg))

        # Inconsistent status
        if curr['sog'] == 0 and curr['navigationalstatus'] not in ['Moored', 'At anchor']:
            msg = f"[STATUS MISMATCH] Ship {mmsi}: Status is '{curr['navigationalstatus']}' but speed is 0 at {curr['timestamp']}"
            alerts.append(msg)
            locations.append((lat, lon, msg))

# Print alerts
for alert in alerts:
    print(alert)
print(f"\n✅ Total Alerts Detected: {len(alerts)}")

# ---------- Map visualization ----------
m = folium.Map(location=[9.25, 76.75], zoom_start=7)
marker_cluster = MarkerCluster().add_to(m)

for lat, lon, text in locations:
    folium.Marker(
        location=[lat, lon],
        popup=text,
        icon=folium.Icon(color='red', icon='exclamation-sign')
    ).add_to(marker_cluster)

m.save("ship_anomaly_map.html")
print("🗺️ Map saved as 'ship_anomaly_map.html'")
