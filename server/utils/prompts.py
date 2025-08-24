from typing import List, Optional

# Defines the shape of a single activity. Used in the main JSON schema.
_ACTIVITY_SHAPE = """
{
    "title": "string",
    "description": "string (must be 2-3 sentences)",
    "locationName": "string (neighborhood, city)",
    "lat": "float | null",
    "lng": "float | null",
    "costEstimate": "string (e.g., $, $$, $$$, or Free)",
    "tips": "string (1-2 practical tips)",
    "imageUrl": ""
}
""".strip()

# Defines the main JSON schema for the itinerary.
_JSON_SCHEMA = f"""
{{
  "destination": "string",
  "startDate": "ISO date (YYYY-MM-DD)",
  "endDate": "ISO date (YYYY-MM-DD)",
  "budget": "string (e.g., 'budget-friendly', 'moderate', 'luxury')",
  "interests": ["string"],
  "mood": "string",
  "totalEstimatedCost": "string (e.g., '$500-$700 USD')",
  "tips": ["string (2-3 general tips for the trip)"],
  "days": [
    {{
      "date": "ISO date (YYYY-MM-DD)",
      "summary": "string (A brief summary of the day's theme)",
      "morning": {_ACTIVITY_SHAPE},
      "afternoon": {_ACTIVITY_SHAPE},
      "evening": {_ACTIVITY_SHAPE},
      "food": {{
        "mustTryDishes": [
          {{
            "name": "string (dish name)",
            "description": "string (why it's a must-try)",
            "region": "string (city or region)",
            "imageUrl": ""
          }}
        ]
      }}
    }}
  ]
}}
""".strip()


def build_itinerary_prompt(
    destination: str,
    start_date: str,
    end_date: str,
    budget: Optional[str],
    interests: List[str],
    mood: Optional[str],
    force_single_day: bool
) -> str:
    """Builds the prompt for generating a full travel itinerary."""

    # Construct a clear context string for the LLM
    context = [
        f"- Destination: {destination}",
        f"- Dates: {start_date} to {end_date}",
        f"- Duration: {'Create a plan for a single day' if force_single_day else 'Create a plan for the full date range'}",
        f"- Budget: {budget or 'not specified'}",
        f"- Interests: {', '.join(interests) if interests else 'not specified'}",
        f"- Desired Mood: {mood or 'balanced'}",
        "- Key Instructions: For each day, include at least one 'hidden gem' or lesser-known spot. Avoid generic tourist traps. Be specific and practical in descriptions and tips."
    ]

    return f'''
You are an expert travel planner. Your task is to generate a detailed, personalized itinerary based on the user's request.
You must return a single, valid JSON object that strictly follows this schema. Do not include any markdown formatting or other text outside the JSON.

JSON Schema:
{_JSON_SCHEMA}

User Request Context:
{chr(10).join(context)}
'''.strip()


def build_swap_prompt(
    destination: str,
    date: str,
    budget: Optional[str],
    interests: List[str],
    mood: Optional[str],
    focus_slot: str
) -> str:
    """Builds the prompt for swapping a single activity."""

    context = [
        f"- Destination: {destination}",
        f"- Date: {date}",
        f"- Budget: {budget or 'not specified'}",
        f"- Interests: {', '.join(interests) if interests else 'not specified'}",
        f"- Desired Mood: {mood or 'balanced'}",
        f"- Focus: Generate a new, creative, and non-touristy idea for the '{focus_slot}' slot."
    ]

    return f'''
You are an expert travel planner. Your task is to regenerate a single day of an itinerary, with a specific focus on swapping one activity.
You must return a single, valid JSON object representing the entire day, following the schema.
The '{focus_slot}' activity must be a fresh, unique idea. The other activities can be placeholders but must still be valid.

JSON Schema (for one day):
{_JSON_SCHEMA}

User Request Context:
{chr(10).join(context)}
'''.strip()