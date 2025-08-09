import json
import os
from typing import List, Optional
from datetime import datetime, timedelta

# Try to import OpenAI, but don't fail if it's not available
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.prompts import build_itinerary_prompt, build_swap_prompt


def _client() -> Optional[object]:
    if not OPENAI_AVAILABLE:
        return None
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        return None
    try:
        return OpenAI(api_key=api_key)
    except Exception:
        return None


def _call_model(prompt: str) -> Optional[str]:
    client = _client()
    if not client:
        return None
    try:
        completion = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You are a travel-planning expert that outputs strict JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        return completion.choices[0].message.content
    except Exception:
        return None


def _dates_range(start_date: str, end_date: str):
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        days = []
        cur = start
        while cur <= end:
            days.append(cur.date().isoformat())
            cur += timedelta(days=1)
        return days
    except Exception as e:
        print(f"Error in _dates_range: {e}")
        # Return at least one day if parsing fails
        return [start_date]


def _fallback_activity(title: str, location: str):
    return {
        "title": title,
        "description": f"Explore {title} at {location}.",
        "locationName": location,
        "lat": None,
        "lng": None,
        "costEstimate": "$-$$",
        "tips": "Use public transit; visit off-peak hours.",
        "imageUrl": "",
    }


def _fallback_itinerary(destination: str, start_date: str, end_date: str, budget: Optional[str], interests: List[str], mood: Optional[str]):
    print(f"Creating fallback itinerary for {destination} from {start_date} to {end_date}")
    days = []
    date_range = _dates_range(start_date, end_date)
    print(f"Date range: {date_range}")
    
    for d in date_range:
        day_data = {
            "date": d,
            "summary": f"A {mood or 'balanced'} day in {destination}",
            "morning": _fallback_activity("Hidden neighborhood walk", destination),
            "afternoon": _fallback_activity("Local market visit", destination),
            "evening": _fallback_activity("Small bistro tasting", destination),
            "food": {"mustTryDishes": [{"name": "Signature dish", "description": "A beloved local specialty.", "region": destination, "imageUrl": ""}]},
        }
        days.append(day_data)
        print(f"Added day {d}")
    
    result = {
        "destination": destination,
        "startDate": start_date,
        "endDate": end_date,
        "budget": budget or "flexible",
        "interests": interests,
        "mood": mood or "Relaxing",
        "totalEstimatedCost": "Varies",
        "tips": ["Carry a transit card", "Book tickets ahead for popular spots"],
        "days": days,
    }
    print(f"Fallback itinerary created with {len(days)} days")
    return result


def generate_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    budget: Optional[str],
    interests: List[str],
    mood: Optional[str],
    force_single_day: bool = False,
    focus_slot: Optional[str] = None,
):
    try:
        prompt = build_swap_prompt(destination, start_date, end_date, budget, interests, mood, focus_slot) if focus_slot else build_itinerary_prompt(destination, start_date, end_date, budget, interests, mood, force_single_day)
        raw = _call_model(prompt)
        if raw is None:
            # Local fallback JSON
            print(f"Using fallback itinerary for {destination}")
            data = _fallback_itinerary(destination, start_date, end_date, budget, interests, mood)
            if focus_slot:
                # If swapping, only one day and focus slot replaced; keep others simple
                single_day = data["days"][0]
                data = {**data, "days": [single_day]}
            return data
        try:
            data = json.loads(raw)
            return data
        except Exception as e:
            print(f"JSON parsing error: {e}")
            start_idx = raw.find("{")
            end_idx = raw.rfind("}")
            if start_idx != -1 and end_idx != -1:
                try:
                    data = json.loads(raw[start_idx:end_idx + 1])
                    return data
                except:
                    pass
            # final fallback
            print(f"Using final fallback for {destination}")
            data = _fallback_itinerary(destination, start_date, end_date, budget, interests, mood)
            return data
    except Exception as e:
        print(f"Error in generate_itinerary: {e}")
        # Return fallback if everything fails
        return _fallback_itinerary(destination, start_date, end_date, budget, interests, mood) 