"""
Dispatch Logic Module
Routing engine that calculates best path, ETA, and prioritisation based on
emergency severity and actual distance to the assigned hospital.
"""

import math

# Mapping: severity -> dispatch resource
ASSIGNMENT_RULES = {
    "High": "Nearest Hospital",
    "Medium": "Available Ambulance",
    "Low": "Waiting Queue",
}

# Average ambulance speed (km/h) by severity / priority
SPEED_BY_SEVERITY = {
    "High": 80,    # lights & sirens, fastest route
    "Medium": 60,  # priority driving
    "Low": 40,     # normal traffic
}

# Priority ranking (lower number = higher priority)
PRIORITY_RANK = {"High": 1, "Medium": 2, "Low": 3}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two lat/lon points in km."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def calculate_route(patient_lat: float, patient_lon: float,
                    hospital_lat: float, hospital_lon: float) -> float:
    """
    Simple routing engine: straight-line distance × 1.3 road-factor.
    Returns estimated road distance in km.
    """
    straight = haversine_km(patient_lat, patient_lon, hospital_lat, hospital_lon)
    return round(straight * 1.3, 2)  # road-network multiplier


def calculate_eta(distance_km: float, severity: str) -> float:
    """Return ETA in minutes based on route distance and severity-based speed."""
    speed = SPEED_BY_SEVERITY.get(severity, 50)
    return round((distance_km / speed) * 60, 1)


def assign_dispatch(severity: str) -> str:
    """Return the dispatch assignment string for the given severity level."""
    return ASSIGNMENT_RULES.get(severity, "Unknown")


def process_record(record: dict) -> dict:
    """
    Take a single emergency record and return a full dispatch-result dict
    including route distance, ETA, and priority ranking.
    """
    severity = record["Severity"]
    route_km = calculate_route(
        record["Patient_Lat"], record["Patient_Lon"],
        record["Hospital_Lat"], record["Hospital_Lon"],
    )
    eta = calculate_eta(route_km, severity)
    return {
        "ID": record["ID"],
        "Patient_Lat": record["Patient_Lat"],
        "Patient_Lon": record["Patient_Lon"],
        "Severity": severity,
        "Priority": PRIORITY_RANK.get(severity, 9),
        "Hospital": record["Hospital"],
        "Route_Distance_km": route_km,
        "Speed_kmh": SPEED_BY_SEVERITY.get(severity, 50),
        "ETA_min": eta,
        "Assigned_To": assign_dispatch(severity),
    }
