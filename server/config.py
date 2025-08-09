import os

# You can set your API keys here directly
# Replace the empty strings with your actual API keys

# OpenAI Configuration
OPENAI_API_KEY = ""  # Replace with your OpenAI API key (starts with sk-)
OPENAI_MODEL = "gpt-4o-mini"

# Optional APIs
PEXELS_API_KEY = ""  # Replace with your Pexels API key
OPENWEATHER_API_KEY = ""  # Replace with your OpenWeather API key

# Server Configuration
PORT = 5001

# Set environment variables if keys are provided
if OPENAI_API_KEY:
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
if PEXELS_API_KEY:
    os.environ["PEXELS_API_KEY"] = PEXELS_API_KEY
if OPENWEATHER_API_KEY:
    os.environ["OPENWEATHER_API_KEY"] = OPENWEATHER_API_KEY 