# London Bus Tour 🚌

An AI-powered audio tour app for London double-decker buses. Discover the hidden history and interesting facts about London as you ride on the upper deck.

## Features

- 🎧 **Audio-first experience** - Look at the world, not your screen
- 🤖 **AI-generated narratives** - Unique, contextual stories for every location
- 📍 **Automatic route detection** - No manual input needed
- 🗺️ **City-wide coverage** - Explore anywhere, not just tourist hotspots
- 🔊 **Natural TTS voices** - High-quality AI voice synthesis
- ⏯️ **Playback controls** - Pause, skip, and replay segments
- 📱 **Progressive Web App** - Install on your phone, works like a native app

## How It Works

1. Open the app on your phone while on a London bus
2. Sit on the upper deck, preferably front row
3. Put on your headphones
4. The app automatically detects your bus route
5. Audio plays 20 seconds before each point of interest
6. Look out the window and enjoy the tour!

## Tech Stack

**Backend:**
- Python 3.9+
- Flask (API server)
- OpenAI API (content generation & TTS)
- TfL Unified API (bus tracking)
- OpenStreetMap/Overpass API (POI data)

**Frontend:**
- Vanilla JavaScript (no frameworks)
- HTML5 Geolocation API
- Web Audio API
- Service Workers (PWA)

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- OpenAI API key
- (Optional) Transport for London API key for higher rate limits

### Installation

1. **Clone the repository**
   ```bash
   cd london-bus-tour
   ```

2. **Set up Python virtual environment**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:
   ```
   OPENAI_API_KEY=sk-your-key-here
   TFL_APP_KEY=your-tfl-key-here  # Optional
   ```

5. **Get an OpenAI API key**
   - Go to https://platform.openai.com/api-keys
   - Create a new API key
   - Add it to your `.env` file

6. **(Optional) Get a TfL API key**
   - Register at https://api-portal.tfl.gov.uk/
   - Create an app to get an API key
   - Add it to your `.env` file

### Running the Application

1. **Start the Flask backend**
   ```bash
   cd backend
   source venv/bin/activate
   python app.py
   ```

   The server will start on `http://localhost:5000`

2. **Access the app**
   - Open your browser to `http://localhost:5000`
   - For mobile testing, use your computer's IP address: `http://192.168.x.x:5000`

3. **Testing on mobile**
   - Connect your phone to the same WiFi network
   - Find your computer's local IP address
   - Open `http://YOUR_IP:5000` on your phone's browser
   - Grant location permissions when prompted

### Production Deployment

For production deployment, consider:

1. **Use a production WSGI server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Enable HTTPS** (required for geolocation on mobile)
   - Use a reverse proxy like nginx
   - Get SSL certificates (Let's Encrypt)

3. **Deploy to a cloud platform**
   - Heroku, Railway, Render, or similar
   - Set environment variables in platform settings

4. **Add Redis for caching** (recommended for production)
   ```bash
   pip install redis
   ```

## API Endpoints

- `GET /` - Serve the PWA
- `POST /api/detect-bus` - Detect nearby bus route
- `POST /api/upcoming-pois` - Get upcoming points of interest
- `POST /api/generate-narrative` - Generate AI narrative for a POI
- `POST /api/generate-audio` - Convert text to speech
- `GET /api/health` - Health check

## Project Structure

```
london-bus-tour/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Environment variables template
│   └── services/
│       ├── location_service.py   # GPS calculations
│       ├── tfl_service.py        # TfL API integration
│       ├── poi_service.py        # POI data fetching
│       ├── content_service.py    # AI narrative generation
│       └── tts_service.py        # Text-to-speech
├── frontend/
│   ├── index.html            # Main HTML file
│   ├── manifest.json         # PWA manifest
│   ├── service-worker.js     # Service worker for offline
│   ├── css/
│   │   └── style.css         # Styles
│   └── js/
│       ├── main.js           # Main application logic
│       ├── location-service.js  # GPS tracking
│       └── audio-player.js   # Audio playback management
└── static/
    └── audio/                # Cached TTS audio files
```

## Configuration

### Audio Timing
Edit `frontend/js/main.js` to adjust timing:
```javascript
const TRIGGER_TIME = 20; // Seconds before POI to start audio
const UPDATE_INTERVAL = 5000; // How often to check for new POIs (ms)
```

### Content Generation
Edit `backend/services/content_service.py` to adjust narrative style and length.

### TTS Voice
Change voice in settings panel or edit `backend/services/tts_service.py`:
- Available voices: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`

## Troubleshooting

**Location not working:**
- Ensure HTTPS is enabled (required for geolocation)
- Check browser permissions
- On iOS, location must be enabled in Settings > Safari

**No bus detected:**
- Make sure you're actually on or very close to a London bus
- Check that TfL API is accessible
- Try moving closer to a bus stop

**Audio not playing:**
- Check volume settings
- Ensure OpenAI API key is valid
- Check browser console for errors

**Slow content generation:**
- Consider caching narratives in a database
- Use `gpt-4o-mini` for faster responses (already default)
- Pre-generate content for popular routes

## Future Enhancements

- [ ] Multiple language support
- [ ] Offline mode with pre-cached routes
- [ ] User-submitted points of interest
- [ ] Integration with more POI databases
- [ ] Historical photos and images
- [ ] Voice selection in settings
- [ ] Route recommendations
- [ ] Social features (share favorite tours)

## License

MIT License - feel free to use and modify!

## Credits

- Transport for London for the TfL API
- OpenStreetMap contributors for POI data
- OpenAI for GPT and TTS capabilities
