import requests
from typing import Dict, Any

USER_AGENT = "weekend-itinerary-planner/1.0"


def geocode(place: str, city_hint: str = ""):
    if not place and not city_hint:
        return None
    q = f"{place}, {city_hint}" if city_hint else place
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": q, "format": "json", "limit": 1},
            headers={"User-Agent": USER_AGENT},
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        return None
    return None


def enrich_itinerary_with_coordinates(itinerary: Dict[str, Any], destination_hint: str) -> Dict[str, Any]:
    for day in itinerary.get("days", []):
        for slot in ("morning", "afternoon", "evening"):
            activity = day.get(slot)
            if not activity:
                continue
            if activity.get("lat") is not None and activity.get("lng") is not None:
                continue
            loc = activity.get("locationName") or activity.get("title")
            coords = geocode(loc, destination_hint)
            if coords:
                lat, lng = coords
                activity["lat"] = lat
                activity["lng"] = lng
    return itinerary 