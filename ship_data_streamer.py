import pandas as pd
import random
import time
from datetime import datetime

# Setup file and ship
csv_file = "live_ais_stream.csv"
mmsi = 123456789
lat, lon = 8.5, 74.5  # Start position in sea

# Create header if file doesn't exist
try:
    pd.read_csv(csv_file)
except FileNotFoundError:
    df = pd.DataFrame(columns=['mmsi', 'timestamp', 'latitude', 'longitude', 'sog', 'heading', 'navigationalstatus'])
    df.to_csv(csv_file, index=False)

while True:
    sog = round(random.uniform(5, 12), 2)
    heading = random.choice([0, 45, 90, 135, 180, 225, 270, 315])
    status = "Under way using engine"
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Move randomly but slightly
    lat += random.uniform(-0.01, 0.01)
    lon += random.uniform(-0.01, 0.01)

    # Clamp to sea area
    lat = max(7.5, min(lat, 9.5))
    lon = max(72.5, min(lon, 75.5))

    new_data = pd.DataFrame([{
        'mmsi': mmsi,
        'timestamp': timestamp,
        'latitude': round(lat, 6),
        'longitude': round(lon, 6),
        'sog': sog,
        'heading': heading,
        'navigationalstatus': status
    }])

    new_data.to_csv(csv_file, mode='a', header=False, index=False)
    print(f"📡 New AIS record sent: {timestamp}, lat={lat}, lon={lon}")
    time.sleep(5)  # Wait 5 seconds before next point
