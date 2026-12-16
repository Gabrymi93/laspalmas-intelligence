"""
Fetch GTFS Guaguas Municipales desde el feed oficial.

Source: https://www.guaguas.com/transit/google_transit.zip
Output:
  parquet/movilidad/gtfs_routes.parquet
  parquet/movilidad/gtfs_trips.parquet
  parquet/movilidad/gtfs_stop_times.parquet
  parquet/movilidad/gtfs_stops.parquet
  parquet/movilidad/gtfs_calendar.parquet
  parquet/movilidad/gtfs_calendar_exceptions.parquet
"""
import io
import os
import sys
import zipfile

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from http_utils import fetch_bytes

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "parquet", "movilidad")
os.makedirs(OUT, exist_ok=True)

URL = "https://www.guaguas.com/transit/google_transit.zip"
HEADERS = {"User-Agent": "Mozilla/5.0"}

MEMBERS = {
    "routes.txt": "gtfs_routes.parquet",
    "calendar.txt": "gtfs_calendar.parquet",
    "calendar_dates.txt": "gtfs_calendar_exceptions.parquet",
    "trips.txt": "gtfs_trips.parquet",
    "stop_times.txt": "gtfs_stop_times.parquet",
}

print("[gtfs] Descargando feed oficial...")
payload = fetch_bytes(URL, timeout=120, headers=HEADERS)
print(f"  -> {len(payload)} bytes")

with zipfile.ZipFile(io.BytesIO(payload)) as zf:
    for member, outfile in MEMBERS.items():
        with zf.open(member) as fh:
            df = pd.read_csv(fh, encoding="utf-8-sig")
        df.to_parquet(os.path.join(OUT, outfile), index=False)
        print(f"  -> {outfile}: {len(df)} rows")

    with zf.open("stops.txt") as fh:
        stops = pd.read_csv(fh, encoding="utf-8-sig")
    stops = stops[["stop_id", "stop_name", "stop_lat", "stop_lon"]]
    stops.to_parquet(os.path.join(OUT, "gtfs_stops.parquet"), index=False)
    print(f"  -> gtfs_stops.parquet: {len(stops)} rows")

print("Done.")
