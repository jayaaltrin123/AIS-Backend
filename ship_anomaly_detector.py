import pandas as pd
import folium
from folium.plugins import MarkerCluster
import random
from datetime import datetime, timedelta

# Step 1: Generate simulated AIS data
def generate_ship_data(mmsi, start_lat, start_lon, mode, n_points=12):
    lat = start_lat
    lon = start_lon
    timestamp = datetime(2025, 7, 13, 10, 0, 0)
    records = []

    for _ in range(n_points):
        sog = random.uniform(5, 15) if mode == "zigzag" else random.uniform(0.2, 0.8)
        heading = random.choice([0, 45, 90, 135, 180, 225, 270, 315]) if mode == "zigzag" else random.uniform(0, 360)
        status = "Under way using engine" if mode == "zigzag" else "Drifting"

        # Movement logic
        if mode == "zigzag":
            lat += random.uniform(0.01, 0.03) * random.choice([-1, 1])
            lon += random.uniform(0.01, 0.03) * random.choice([-1, 1])
        else:
            lat += random.uniform(0.0005, 0.0015)
            lon += random.uniform(0.0005, 0.0015)

        # ✅ Clamp strictly to sea (Arabian Sea off India's west coast)
        lat = max(7.5, min(lat, 9.5))
        lon = max(72.5, min(lon, 75.5))

        records.append([
            mmsi,
            timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            round(lat, 6),
            round(lon, 6),
            round(sog, 2),
            round(heading, 2),
            status
        ])

        timestamp += timedelta(minutes=5)

    return records


# Step 2: Create AIS dataset for multiple ships
def create_simulated_ais_data(filename="live_simulated_ais_data.csv"):
    all_ships = []
    all_ships += generate_ship_data(111111111, 8.5, 74.2, "zigzag")
    all_ships += generate_ship_data(222222222, 8.7, 74.0, "drift")
    all_ships += generate_ship_data(333333333, 8.9, 74.3, "drift")
    all_ships += generate_ship_data(444444444, 9.0, 75.0, "zigzag")

    columns = ['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus']
    df = pd.DataFrame(all_ships, columns=columns)
    df.to_csv(filename, index=False)
    print(f"✅ Simulated AIS data saved to: {filename}")
    return filename


# Step 3: Analyze AIS data and generate alerts + map
def analyze_ais_data_and_generate_map(csv_file):
    df = pd.read_csv(csv_file)
    df.columns = df.columns.str.strip()
    df = df[['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus']].dropna()
    df = df.sort_values(by=['mmsi', 'timestamp'])

    alerts = []
    locations = []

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

            # Sudden speed drop
            speed_drop = prev['sog'] - curr['sog']
            if speed_drop > 5:
                msg = f"[SPEED DROP] Ship {mmsi}: Speed dropped from {prev['sog']} to {curr['sog']} knots at {curr['timestamp']}"
                alerts.append(msg)
                locations.append((lat, lon, msg))

            # Inconsistent status
            if curr['sog'] == 0 and curr['navigationalstatus'] not in ['Moored', 'At anchor']:
                msg = f"[STATUS MISMATCH] Ship {mmsi}: '{curr['navigationalstatus']}' but speed is 0 at {curr['timestamp']}"
                alerts.append(msg)
                locations.append((lat, lon, msg))

    # Show alerts
    for alert in alerts:
        print(alert)
    print(f"\n🚨 Total Alerts Detected: {len(alerts)}")

    # Step 4: Map visualization
    m = folium.Map(location=[8.5, 74.0], zoom_start=6)
    marker_cluster = MarkerCluster().add_to(m)

    for lat, lon, text in locations:
        folium.Marker(
            location=[lat, lon],
            popup=text,
            icon=folium.Icon(color='red', icon='exclamation-sign')
        ).add_to(marker_cluster)

    map_file = "ship_live_anomaly_map.html"
    m.save(map_file)
    print(f"🗺️ Map saved as: {map_file}")


# Step 5: Run full pipeline
if __name__ == "__main__":
    filename = create_simulated_ais_data()
    analyze_ais_data_and_generate_map(filename)
