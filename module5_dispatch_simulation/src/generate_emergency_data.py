"""
Emergency Data Generator
Generates 200 random emergency records and saves them to dataset/dispatch.csv.
"""

import os
import random
import csv
import math

# Configuration constants
NUM_RECORDS = 200
LATITUDE_RANGE = (16.2, 17.0)
LONGITUDE_RANGE = (80.3, 81.2)
SEVERITY_LEVELS = ["Low", "Medium", "High"]
HOUR_RANGE = (1, 24)
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "dataset", "dispatch.csv")

# Hospitals in the region (name, latitude, longitude)
HOSPITALS = [
    ("City General Hospital", 16.5062, 80.6480),
    ("Apollo Emergency Center", 16.7750, 80.8200),
    ("District Trauma Hospital", 16.3500, 80.4600),
    ("Sri Lakshmi Hospital", 16.8500, 81.0000),
    ("Government General Hospital", 16.4400, 80.6200),
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance between two points in km."""
    R = 6371.0  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def nearest_hospital(lat: float, lon: float) -> tuple:
    """Return (name, lat, lon, distance_km) of the nearest hospital."""
    best = None
    for name, hlat, hlon in HOSPITALS:
        d = haversine_km(lat, lon, hlat, hlon)
        if best is None or d < best[3]:
            best = (name, hlat, hlon, round(d, 2))
    return best


def generate_record(record_id: int) -> dict:
    """Generate a single emergency record with random but realistic values."""
    lat = round(random.uniform(*LATITUDE_RANGE), 4)
    lon = round(random.uniform(*LONGITUDE_RANGE), 4)
    severity = random.choice(SEVERITY_LEVELS)
    h_name, h_lat, h_lon, h_dist = nearest_hospital(lat, lon)
    return {
        "ID": record_id,
        "Patient_Lat": lat,
        "Patient_Lon": lon,
        "Severity": severity,
        "Hour": random.randint(*HOUR_RANGE),
        "Hospital": h_name,
        "Hospital_Lat": h_lat,
        "Hospital_Lon": h_lon,
        "Distance_km": h_dist,
    }


def generate_all_records(n: int = NUM_RECORDS) -> list[dict]:
    """Generate a list of n emergency records."""
    return [generate_record(i + 1) for i in range(n)]


def save_to_csv(records: list[dict], path: str) -> None:
    """Write the list of record dicts to a CSV file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fieldnames = ["ID", "Patient_Lat", "Patient_Lon", "Severity", "Hour",
                  "Hospital", "Hospital_Lat", "Hospital_Lon", "Distance_km"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"[INFO] {len(records)} emergency records saved to {path}")


def main():
    """Entry point: generate records and persist them."""
    random.seed(42)  # reproducible output
    records = generate_all_records()
    save_to_csv(records, OUTPUT_PATH)


if __name__ == "__main__":
    main()
