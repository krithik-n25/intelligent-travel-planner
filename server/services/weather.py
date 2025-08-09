import os
import requests
from datetime import datetime
from typing import List, Optional
from openai import OpenAI
import json

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")


def _weather_by_coords(lat: str, lng: str) -> dict:
    if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY == "your_openweather_key_here" or not lat or not lng:
        return {}
    try:
        r = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": lat, "lon": lng, "appid": OPENWEATHER_API_KEY, "units": "metric"},
            timeout=15,
        )
        r.raise_for_status()
        return r.json()
    except Exception:
        return {}


def whats_next_suggestions(destination: Optional[str] = None, lat: Optional[str] = None, lng: Optional[str] = None) -> List[dict]:
    weather = _weather_by_coords(lat, lng) if lat and lng else {}
    now_iso = datetime.utcnow().isoformat()
    weather_summary = weather.get("weather", [{}])[0].get("description", "")
    temp = weather.get("main", {}).get("temp")

    instructions = (
        "You are a smart travel assistant. Suggest 3 spontaneous nearby activities NOW, based on current time, weather, and destination context. "
        "Each suggestion should be a JSON object with: title, description, recommendedTransport, estCost, reason (tie to weather/time), and if outside is bad, prefer indoor options."
    )

    content = {
        "instructions": instructions,
        "destination": destination,
        "coordinates": {"lat": lat, "lng": lng},
        "currentTimeUTC": now_iso,
        "weather": {"summary": weather_summary, "tempC": temp},
    }

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    resp = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Return strict JSON: {\"suggestions\":[...]} only."},
            {"role": "user", "content": str(content)},
        ],
        temperature=0.6,
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content
    try:
        data = json.loads(raw)  # type: ignore[name-defined]
    except Exception:
        # fallback minimal structure
        data = {"suggestions": []}
    return data.get("suggestions", []) 