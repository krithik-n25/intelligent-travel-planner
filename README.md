# 🌍 Intelligent Travel Planner

An AI-powered travel planning application that crafts dynamic, personalized itineraries by blending user preferences with real-world context. Built with Flask, Tailwind CSS, and modern web technologies.

## ✨ Features

- 🤖 **AI-Powered Itinerary Generation** - Uses OpenAI GPT to create personalized travel plans
- 🎨 **Modern UI/UX** - Beautiful gradient backgrounds, smooth animations, and responsive design
- 🗺️ **Interactive Maps** - View activities on Google Maps with coordinates
- 🖼️ **Image Enrichment** - Automatic image fetching from Pexels API
- 🌤️ **Weather-Aware Suggestions** - Context-aware recommendations based on weather
- 📄 **PDF Export** - Download your itinerary as a shareable PDF
- 🔄 **Dynamic Controls** - Regenerate entire days or swap individual activities
- 💾 **Persistence** - Save trips to SQLite database
- 🎯 **Smart Recommendations** - Hidden gems and local favorites

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key (optional but recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/intelligent-travel-planner.git
   cd intelligent-travel-planner
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1  # Windows PowerShell
   # or
   source .venv/bin/activate     # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r server/requirements.txt
   ```

4. **Configure API keys** (optional)
   
   Edit `server/config.py`:
   ```python
   # OpenAI Configuration
   OPENAI_API_KEY = "sk-your-actual-openai-key-here"
   OPENAI_MODEL = "gpt-4o-mini"
   
   # Optional APIs
   PEXELS_API_KEY = "your-pexels-key-here"
   OPENWEATHER_API_KEY = "your-openweather-key-here"
   ```

5. **Run the application**
   ```bash
   cd server
   python app.py
   ```

6. **Open your browser**
   Visit `http://127.0.0.1:5001/`

## 🎯 Usage

1. **Fill out the form** with your destination, dates, budget, interests, and mood
2. **Generate itinerary** - Get AI-powered recommendations
3. **Customize** - Regenerate days or swap activities
4. **Export** - Download as PDF or view on maps
5. **Explore** - Use "What's Next?" for weather-aware suggestions

## 🏗️ Architecture

```
intelligent-travel-planner/
├── server/                 # Flask backend
│   ├── app.py             # Main application
│   ├── config.py          # Configuration
│   ├── database.py        # Database setup
│   ├── models.py          # SQLAlchemy models
│   ├── requirements.txt   # Python dependencies
│   ├── services/          # Business logic
│   │   ├── llm.py        # OpenAI integration
│   │   ├── images.py     # Pexels integration
│   │   ├── geo.py        # Geocoding
│   │   └── weather.py    # Weather API
│   ├── templates/         # HTML templates
│   │   ├── index.html    # Main form
│   │   └── trip.html     # Itinerary view
│   └── utils/            # Utilities
│       ├── pdf.py        # PDF generation
│       └── prompts.py    # AI prompts
├── README.md             # Project documentation
└── .gitignore           # Git ignore rules
```

## 🔧 Configuration

### Environment Variables

You can set these environment variables or edit `server/config.py`:

- `OPENAI_API_KEY` - Your OpenAI API key
- `PEXELS_API_KEY` - Pexels API key for images
- `OPENWEATHER_API_KEY` - OpenWeather API key for weather data
- `PORT` - Server port (default: 5001)

### API Keys Setup

1. **OpenAI API Key**
   - Visit [OpenAI Platform](https://platform.openai.com/api-keys)
   - Create a new secret key
   - Add to `config.py` or environment variables

2. **Pexels API Key** (optional)
   - Visit [Pexels API](https://www.pexels.com/api/)
   - Sign up for free account
   - Get API key

3. **OpenWeather API Key** (optional)
   - Visit [OpenWeather API](https://openweathermap.org/api)
   - Sign up for free account
   - Get API key

## 🎨 UI Features

- **Gradient backgrounds** with glass-morphism effects
- **Smooth animations** and hover effects
- **Responsive design** for mobile and desktop
- **Interactive cards** with lift effects
- **Modern typography** and spacing
- **Loading states** and feedback

## 🔄 Development

### Running in Development Mode

```bash
cd server
python app.py
```

The server will run on `http://127.0.0.1:5001/` with auto-reload enabled.

### Project Structure

- **Flask Backend** - RESTful API with server-rendered templates
- **SQLAlchemy** - Database ORM with SQLite
- **Tailwind CSS** - Utility-first CSS framework
- **Font Awesome** - Icon library
- **ReportLab** - PDF generation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for AI capabilities
- Pexels for image API
- OpenWeather for weather data
- Tailwind CSS for styling
- Flask for web framework

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/yourusername/intelligent-travel-planner/issues) page
2. Create a new issue with detailed information
3. Include error messages and steps to reproduce

---

**Made with ❤️ for travelers everywhere** 