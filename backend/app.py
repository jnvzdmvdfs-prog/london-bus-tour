from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os
from dotenv import load_dotenv

# Import service modules
from services.location_service import LocationService
from services.tfl_service import TfLService
from services.poi_service import POIService
from services.content_service import ContentService
from services.tts_service import TTSService

load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Initialize services
location_service = LocationService()
tfl_service = TfLService()
poi_service = POIService()
content_service = ContentService()
tts_service = TTSService()

@app.route('/')
def index():
    """Serve the main PWA app"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/detect-bus', methods=['POST'])
def detect_bus():
    """
    Detect which bus route the user is on based on their GPS location
    Expected input: { "lat": float, "lon": float }
    Returns: { "route": string, "direction": string, "bus_id": string }
    """
    data = request.json
    lat = data.get('lat')
    lon = data.get('lon')

    if not lat or not lon:
        return jsonify({"error": "Missing lat or lon"}), 400

    try:
        bus_info = tfl_service.detect_nearby_bus(lat, lon)
        return jsonify(bus_info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/upcoming-pois', methods=['POST'])
def get_upcoming_pois():
    """
    Get upcoming points of interest based on current location and bus route
    Expected input: { "lat": float, "lon": float, "route": string, "direction": string }
    Returns: [ { "id": string, "name": string, "lat": float, "lon": float, "distance": float, "eta_seconds": float } ]
    """
    data = request.json
    lat = data.get('lat')
    lon = data.get('lon')
    route = data.get('route')
    direction = data.get('direction')

    if not all([lat, lon, route]):
        return jsonify({"error": "Missing required parameters"}), 400

    try:
        # Get bus speed estimate
        bus_speed = tfl_service.estimate_bus_speed(route, lat, lon)

        # Get POIs within ~500m ahead
        pois = poi_service.get_pois_along_route(lat, lon, route, direction, max_distance=500)

        # Calculate ETA for each POI
        for poi in pois:
            poi['eta_seconds'] = location_service.calculate_eta(
                lat, lon, poi['lat'], poi['lon'], bus_speed
            )

        # Filter to POIs we should trigger soon (within next 60 seconds)
        upcoming = [poi for poi in pois if 0 < poi['eta_seconds'] <= 60]

        return jsonify(upcoming)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-narrative', methods=['POST'])
def generate_narrative():
    """
    Generate AI narrative for a point of interest
    Expected input: { "poi_id": string, "poi_name": string, "poi_type": string, "direction": string }
    Returns: { "narrative": string, "duration_estimate": float }
    """
    data = request.json
    poi_id = data.get('poi_id')
    poi_name = data.get('poi_name')
    poi_type = data.get('poi_type')
    direction = data.get('direction', 'left')

    if not poi_name:
        return jsonify({"error": "Missing poi_name"}), 400

    try:
        narrative = content_service.generate_narrative(
            poi_id, poi_name, poi_type, direction
        )
        return jsonify(narrative)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-audio', methods=['POST'])
def generate_audio():
    """
    Generate audio from text using TTS
    Expected input: { "text": string }
    Returns: audio file stream
    """
    data = request.json
    text = data.get('text')

    if not text:
        return jsonify({"error": "Missing text"}), 400

    try:
        audio_url = tts_service.generate_audio(text)
        return jsonify({"audio_url": audio_url})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
