import pandas as pd
import random
from datetime import datetime, timedelta

def generate_ship_data(mmsi, start_lat, start_lon, mode, n_points=12):
    """
    Generate AIS data for a ship showing zig-zag or drift behavior within sea boundaries.
    """
    lat = start_lat
    lon = start_lon
    timestamp = datetime(2025, 7, 13, 10, 0, 0)
    records = []

    for _ in range(n_points):
        sog = random.uniform(5, 15) if mode == "zigzag" else random.uniform(0.2, 0.8)
        heading = random.choice([0, 45, 90, 135, 180, 225, 270, 315]) if mode == "zigzag" else random.uniform(0, 360)
        status = "Under way using engine" if mode == "zigzag" else "Drifting"

        # Zig-zag or Drift movement
        if mode == "zigzag":
            lat += random.uniform(0.01, 0.03) * random.choice([-1, 1])
            lon += random.uniform(0.01, 0.03) * random.choice([-1, 1])
        else:
            lat += random.uniform(0.0005, 0.0015)
            lon += random.uniform(0.0005, 0.0015)

        # Clamp within Arabian Sea
        lat = max(8.5, min(lat, 10.0))
        lon = max(76.0, min(lon, 77.5))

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

# Generate ships
zigzag_ship = generate_ship_data(111111111, 9.2, 76.8, "zigzag")
drift_ship = generate_ship_data(222222222, 9.6, 77.0, "drift")

# Combine and save
columns = ['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus']
df = pd.DataFrame(zigzag_ship + drift_ship, columns=columns)
df.to_csv("simulated_ais_data.csv", index=False)

print("✅ Simulated AIS data saved to 'simulated_ais_data.csv'")
