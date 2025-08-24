import json
from typing import List, Optional
from datetime import datetime, timedelta

import config
from utils.prompts import build_itinerary_prompt, build_swap_prompt

# Try to import OpenAI, but handle the case where it's not installed
try:
    from openai import OpenAI, APIError
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class LLMError(Exception):
    """Custom exception for LLM-related errors."""
    pass


def _client() -> OpenAI:
    """Initializes and returns the OpenAI client, raising an error if not configured."""
    if not OPENAI_AVAILABLE:
        raise LLMError("OpenAI library not found. Please install it with 'pip install openai'.")

    api_key = config.OPENAI_API_KEY
    if not api_key or "sk-" not in api_key:
        raise LLMError("OpenAI API key is not configured. Please set it in config.py or as an environment variable.")

    try:
        return OpenAI(api_key=api_key)
    except Exception as e:
        raise LLMError(f"Failed to initialize OpenAI client: {e}")


def _call_model(prompt: str) -> Optional[str]:
    """Calls the OpenAI model and returns the response content, or None on failure."""
    try:
        client = _client()
        completion = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a travel-planning expert that outputs strict JSON only, adhering to the provided schema."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        return completion.choices[0].message.content
    except APIError as e:
        print(f"OpenAI API error: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred in _call_model: {e}")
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
    """
    Creates a personalized, dynamic fallback itinerary based on user interests.
    This provides a better experience when the LLM is unavailable.
    """
    print(f"Creating dynamic fallback itinerary for {destination}")

    # Define fallback activities based on interests
    interest_activities = {
        "History": ["Historical walking tour", "Visit a local museum", "Explore ancient ruins"],
        "Nature": ["Hike in a nearby park", "Visit a botanical garden", "Walk along the waterfront"],
        "Nightlife": ["Explore the bar scene", "Listen to live music", "Go to a dance club"],
        "Food": ["Take a cooking class", "Go on a food tour", "Visit a farmers' market"],
        "Art": ["Visit an art gallery", "Explore street art", "See a local play"],
        "Shopping": ["Explore local boutiques", "Visit a famous market", "Walk down a main shopping street"],
    }
    default_activities = ["Explore a hidden neighborhood", "Visit a local landmark", "Enjoy a scenic view"]

    # Select activities based on user's interests
    activities = []
    if interests:
        for interest in interests:
            if interest in interest_activities:
                activities.extend(interest_activities[interest])

    # Ensure there are always at least 3 activities
    if len(activities) < 3:
        activities.extend(default_activities)

    days = []
    date_range = _dates_range(start_date, end_date)
    
    for i, d in enumerate(date_range):
        day_data = {
            "date": d,
            "summary": f"A {mood or 'balanced'} day exploring the best of {destination}",
            "morning": _fallback_activity(activities[i % len(activities)], destination),
            "afternoon": _fallback_activity(activities[(i + 1) % len(activities)], destination),
            "evening": _fallback_activity(activities[(i + 2) % len(activities)], destination),
            "food": {
                "mustTryDishes": [{"name": "Local specialty", "description": "A must-try dish from this region.", "region": destination, "imageUrl": ""}]
            },
        }
        days.append(day_data)

    return {
        "destination": destination,
        "startDate": start_date,
        "endDate": end_date,
        "budget": budget or "flexible",
        "interests": interests,
        "mood": mood or "Relaxing",
        "totalEstimatedCost": "Varies",
        "tips": ["Check public transport schedules", "Stay hydrated", "Wear comfortable shoes"],
        "days": days,
    }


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
        # Determine which prompt to use
        if focus_slot:
            prompt = build_swap_prompt(destination, start_date, budget, interests, mood, focus_slot)
        else:
            prompt = build_itinerary_prompt(destination, start_date, end_date, budget, interests, mood, force_single_day)

        # Call the model
        raw_response = _call_model(prompt)

        # If the model fails, use the fallback
        if raw_response is None:
            print(f"LLM call failed, using fallback itinerary for {destination}")
            return _fallback_itinerary(destination, start_date, end_date, budget, interests, mood)

        # Parse the JSON response
        try:
            data = json.loads(raw_response)
            return data
        except json.JSONDecodeError:
            print("Failed to parse JSON from LLM response, using fallback.")
            return _fallback_itinerary(destination, start_date, end_date, budget, interests, mood)

    except LLMError as e:
        # This catches configuration errors (e.g., missing API key)
        print(f"LLM configuration error: {e}")
        return _fallback_itinerary(destination, start_date, end_date, budget, interests, mood)
    except Exception as e:
        # This catches other unexpected errors
        print(f"An unexpected error occurred in generate_itinerary: {e}")
        return _fallback_itinerary(destination, start_date, end_date, budget, interests, mood) 