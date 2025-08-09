from datetime import datetime
from typing import List, Optional


def build_itinerary_prompt(destination: str, start_date: str, end_date: str, budget: Optional[str], interests: List[str], mood: Optional[str], force_single_day: bool) -> str:
    req_days = "single day only" if force_single_day else "full range"
    return f"""
Return strict JSON with this shape (no markdown):
{{
  "destination": "string",
  "startDate": "ISO date",
  "endDate": "ISO date",
  "budget": "string",
  "interests": ["string"],
  "mood": "string",
  "totalEstimatedCost": "string",
  "tips": ["string"],
  "days": [
    {{
      "date": "ISO date",
      "summary": "string",
      "morning": {{"title": "string", "description": "string", "locationName": "string", "lat": null, "lng": null, "costEstimate": "string", "tips": "string", "imageUrl": ""}},
      "afternoon": {{"title": "string", "description": "string", "locationName": "string", "lat": null, "lng": null, "costEstimate": "string", "tips": "string", "imageUrl": ""}},
      "evening": {{"title": "string", "description": "string", "locationName": "string", "lat": null, "lng": null, "costEstimate": "string", "tips": "string", "imageUrl": ""}},
      "food": {{"mustTryDishes": [{{"name": "string", "description": "string", "region": "string", "imageUrl": ""}}]}}
    }}
  ]
}}

Context:
- Destination: {destination}
- Dates: {start_date} to {end_date} ({req_days})
- Budget: {budget}
- Interests: {', '.join(interests) if interests else 'none'}
- Trip mood: {mood}
- Practical intelligence: include transport suggestions inside each activity's tips and best visit time hints.
- Hidden gems: at least one per day must be a lesser-known spot.
- Avoid generic tourist traps.
""".strip()


def build_swap_prompt(destination: str, start_date: str, end_date: str, budget: Optional[str], interests: List[str], mood: Optional[str], focus_slot: str) -> str:
    return f"""
Return strict JSON exactly in the same schema as the itinerary with ONE day only, but only the {focus_slot} slot must be a different, fresh idea compared to typical tourist attractions. Other slots can be placeholders but still valid JSON objects.
Context:
- Destination: {destination}
- Date: {start_date}
- Budget: {budget}
- Interests: {', '.join(interests) if interests else 'none'}
- Trip mood: {mood}
""".strip() 