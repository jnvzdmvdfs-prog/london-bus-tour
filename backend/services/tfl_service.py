import requests
from geopy.distance import geodesic
import os

class TfLService:
    """Service for interacting with Transport for London API"""

    def __init__(self):
        self.base_url = "https://api.tfl.gov.uk"
        self.app_key = os.getenv('TFL_APP_KEY', '')  # Optional API key for higher rate limits

    def get_nearby_bus_stops(self, lat, lon, radius=200):
        """
        Get bus stops within radius (meters) of location
        """
        url = f"{self.base_url}/StopPoint"
        params = {
            'stopTypes': 'NaptanPublicBusCoachTram',
            'lat': lat,
            'lon': lon,
            'radius': radius
        }
        if self.app_key:
            params['app_key'] = self.app_key

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching bus stops: {e}")
            return {'stopPoints': []}

    def get_bus_arrivals(self, stop_id):
        """
        Get upcoming bus arrivals at a specific stop
        """
        url = f"{self.base_url}/StopPoint/{stop_id}/Arrivals"
        params = {}
        if self.app_key:
            params['app_key'] = self.app_key

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching arrivals: {e}")
            return []

    def detect_nearby_bus(self, lat, lon):
        """
        Detect which bus the user is likely on based on their location
        Returns the most likely bus route and direction
        """
        # Get nearby bus stops
        stops_data = self.get_nearby_bus_stops(lat, lon, radius=100)
        stops = stops_data.get('stopPoints', [])

        if not stops:
            # Try wider radius
            stops_data = self.get_nearby_bus_stops(lat, lon, radius=250)
            stops = stops_data.get('stopPoints', [])

        if not stops:
            return {
                'route': None,
                'direction': None,
                'stop_name': None,
                'confidence': 'none'
            }

        # Get the closest stop
        closest_stop = min(stops, key=lambda s: geodesic(
            (lat, lon),
            (s['lat'], s['lon'])
        ).meters)

        # Get arrivals at this stop
        arrivals = self.get_bus_arrivals(closest_stop['id'])

        if not arrivals:
            return {
                'route': None,
                'direction': None,
                'stop_name': closest_stop.get('commonName'),
                'confidence': 'low'
            }

        # Find buses arriving very soon (within 1 minute = 60 seconds)
        imminent_buses = [a for a in arrivals if a.get('timeToStation', 999) <= 60]

        if imminent_buses:
            # User is likely on the bus arriving soonest
            best_match = min(imminent_buses, key=lambda a: a.get('timeToStation', 999))
        else:
            # Use the next arriving bus
            best_match = min(arrivals, key=lambda a: a.get('timeToStation', 999))

        return {
            'route': best_match.get('lineName'),
            'direction': best_match.get('destinationName'),
            'stop_name': closest_stop.get('commonName'),
            'vehicle_id': best_match.get('vehicleId'),
            'confidence': 'high' if imminent_buses else 'medium'
        }

    def estimate_bus_speed(self, route, lat, lon):
        """
        Estimate current bus speed in meters per second
        Default to typical London bus speed: 5 m/s (~18 km/h in traffic)
        """
        # In a production app, you could use TfL's vehicle tracking API
        # to get real-time speed data. For now, return reasonable defaults.
        return 5.0  # 18 km/h, typical for London buses in traffic

    def get_route_sequence(self, route, direction):
        """
        Get the sequence of stops for a given route and direction
        Useful for predicting upcoming stops
        """
        url = f"{self.base_url}/Line/{route}/Route/Sequence/{direction}"
        params = {}
        if self.app_key:
            params['app_key'] = self.app_key

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching route sequence: {e}")
            return None
