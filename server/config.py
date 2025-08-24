import os

# --- API Configuration ---
# It's recommended to set these as environment variables.
# If you want to set them directly, replace the os.environ.get(...) call with your key.
# Example: OPENAI_API_KEY = "sk-..."

# OpenAI Configuration
# To get a key, visit https://platform.openai.com/api-keys
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Optional APIs
# To get a key, visit https://www.pexels.com/api/
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "")
# To get a key, visit https://openweathermap.org/api
OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")


# --- Server Configuration ---
PORT = int(os.environ.get("PORT", 5001))