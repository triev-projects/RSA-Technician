import math
import random
from datetime import datetime
from typing import Optional


# -----------------------------------------------
# Ticket ID
# -----------------------------------------------

def generate_ticket_id() -> str:
    """
    Format: RSA-YYYYMMDD-XXXX
    e.g.    RSA-20250314-4821
    """
    date_part   = datetime.now().strftime("%Y%m%d")
    random_part = random.randint(1000, 9999)
    return f"RSA-{date_part}-{random_part}"


# -----------------------------------------------
# Distance & ETA
# -----------------------------------------------

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Haversine formula — returns distance in kilometres, rounded to 1 decimal.
    """
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 1)


def estimate_eta_minutes(distance_km: float, avg_speed_kmh: float = 30) -> int:
    """
    Converts distance to estimated travel time in minutes.
    Default 30 km/h for urban Delhi NCR traffic.
    """
    return max(1, round((distance_km / avg_speed_kmh) * 60))


# -----------------------------------------------
# Nearest technician finder
# -----------------------------------------------

def find_nearest_technicians(
    ticket_lat: float,
    ticket_lon: float,
    technicians: list,           # list of dicts with lat, lng, status
    limit: int = 5,
    only_available: bool = True
) -> list:
    """
    Given a ticket location, returns technicians sorted by distance.
    Each result includes distance_km and eta_minutes.
    """
    results = []
    for tech in technicians:
        if only_available and tech.get("status") != "available":
            continue
        dist = calculate_distance(ticket_lat, ticket_lon, tech["lat"], tech["lng"])
        eta  = estimate_eta_minutes(dist)
        results.append({
            **tech,
            "distance_km":  dist,
            "eta_minutes":  eta,
        })
    results.sort(key=lambda x: x["distance_km"])
    return results[:limit]


# -----------------------------------------------
# Formatting helpers
# -----------------------------------------------

def format_datetime(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    return dt.strftime("%d %b %Y %H:%M")


def time_ago(dt: datetime) -> str:
    diff_seconds = (datetime.now() - dt).total_seconds()
    if diff_seconds < 60:
        return "just now"
    if diff_seconds < 3600:
        return f"{int(diff_seconds // 60)}m ago"
    if diff_seconds < 86400:
        return f"{int(diff_seconds // 3600)}h ago"
    return f"{int(diff_seconds // 86400)}d ago"