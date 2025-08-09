# API Key Setup Guide

## Method 1: Direct Configuration (Recommended)

1. **Open `server/config.py`** in your code editor
2. **Replace the empty strings** with your actual API keys:

```python
# OpenAI Configuration
OPENAI_API_KEY = "sk-your-actual-openai-key-here"  # Replace with your OpenAI API key
OPENAI_MODEL = "gpt-4o-mini"

# Optional APIs
PEXELS_API_KEY = "your-pexels-key-here"  # Replace with your Pexels API key
OPENWEATHER_API_KEY = "your-openweather-key-here"  # Replace with your OpenWeather API key
```

3. **Save the file** and restart the Flask server

## Method 2: Environment Variables

If you prefer using environment variables, you can set them in your terminal:

### Windows PowerShell:
```powershell
$env:OPENAI_API_KEY="sk-your-actual-openai-key-here"
$env:PEXELS_API_KEY="your-pexels-key-here"
$env:OPENWEATHER_API_KEY="your-openweather-key-here"
cd server
..\.venv\Scripts\python app.py
```

### Windows Command Prompt:
```cmd
set OPENAI_API_KEY=sk-your-actual-openai-key-here
set PEXELS_API_KEY=your-pexels-key-here
set OPENWEATHER_API_KEY=your-openweather-key-here
cd server
..\.venv\Scripts\python app.py
```

## Getting API Keys

### Required: OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)

### Optional: Pexels API Key (for images)
1. Go to [Pexels API](https://www.pexels.com/api/)
2. Sign up for a free account
3. Get your API key

### Optional: OpenWeather API Key (for weather suggestions)
1. Go to [OpenWeather API](https://openweathermap.org/api)
2. Sign up for a free account
3. Get your API key

## Testing

- **Without API keys**: The app will use fallback itineraries (still works!)
- **With OpenAI key**: You'll get AI-generated itineraries
- **With all keys**: Full experience with images and weather suggestions

## Quick Test

After setting up your keys, visit `http://127.0.0.1:5001/test` to test if the backend is working correctly. 