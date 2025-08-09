import os
import requests
from typing import Dict, Any

PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "")


def _pexels_search(query: str) -> str:
    if not PEXELS_API_KEY or PEXELS_API_KEY == "your_pexels_key_here":
        return ""
    url = "https://api.pexels.com/v1/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": 1}
    try:
        r = requests.get(url, headers=headers, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        photos = data.get("photos", [])
        if photos:
            return photos[0]["src"].get("large") or photos[0]["src"].get("original") or ""
    except Exception:
        return ""
    return ""


def enrich_itinerary_with_images(itinerary: Dict[str, Any]) -> Dict[str, Any]:
    days = itinerary.get("days", [])
    for day in days:
        for slot in ("morning", "afternoon", "evening"):
            activity = day.get(slot)
            if activity and not activity.get("imageUrl"):
                q = f"{activity.get('title','')} {activity.get('locationName','')}"
                activity["imageUrl"] = _pexels_search(q.strip())
        food = day.get("food", {})
        for dish in food.get("mustTryDishes", []) or []:
            if not dish.get("imageUrl"):
                dish["imageUrl"] = _pexels_search(f"{dish.get('name','')} food {dish.get('region','')}")
    return itinerary 