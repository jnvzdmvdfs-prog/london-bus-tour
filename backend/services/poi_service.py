import requests
from geopy.distance import geodesic
import os

class POIService:
    """Service for fetching points of interest"""

    def __init__(self):
        self.cache = {}  # Simple in-memory cache

    def get_pois_along_route(self, lat, lon, route, direction, max_distance=500):
        """
        Get points of interest along the bus route
        Returns POIs within max_distance meters ahead of current position
        """
        # Use Overpass API (OpenStreetMap) to query nearby POIs
        pois = self._query_overpass_api(lat, lon, max_distance)

        # Enrich with Wikipedia/Wikidata information
        enriched_pois = []
        for poi in pois:
            enriched = self._enrich_poi_data(poi)
            if enriched:
                enriched_pois.append(enriched)

        # Sort by distance
        enriched_pois.sort(key=lambda p: p['distance'])

        return enriched_pois

    def _query_overpass_api(self, lat, lon, radius):
        """
        Query OpenStreetMap via Overpass API for interesting POIs
        """
        # Overpass API query for various interesting features
        overpass_url = "http://overpass-api.de/api/interpreter"

        # Query for buildings, monuments, historic sites, museums, etc.
        query = f"""
        [out:json][timeout:10];
        (
          node["historic"](around:{radius},{lat},{lon});
          node["tourism"](around:{radius},{lat},{lon});
          node["amenity"~"theatre|cinema|library|museum|gallery"](around:{radius},{lat},{lon});
          way["historic"](around:{radius},{lat},{lon});
          way["tourism"](around:{radius},{lat},{lon});
          way["building"~"cathedral|church|mosque|synagogue|temple|civic|historic|monument"](around:{radius},{lat},{lon});
        );
        out center;
        """

        try:
            response = requests.post(overpass_url, data={'data': query}, timeout=15)
            response.raise_for_status()
            data = response.json()

            pois = []
            for element in data.get('elements', []):
                poi_lat = element.get('lat')
                poi_lon = element.get('lon')

                # For ways, use center coordinates
                if not poi_lat and 'center' in element:
                    poi_lat = element['center']['lat']
                    poi_lon = element['center']['lon']

                if not poi_lat or not poi_lon:
                    continue

                tags = element.get('tags', {})
                name = tags.get('name', tags.get('name:en', 'Unknown'))

                if name == 'Unknown':
                    continue  # Skip unnamed features

                distance = geodesic((lat, lon), (poi_lat, poi_lon)).meters

                pois.append({
                    'id': element.get('id'),
                    'name': name,
                    'lat': poi_lat,
                    'lon': poi_lon,
                    'distance': distance,
                    'type': tags.get('historic') or tags.get('tourism') or tags.get('building') or tags.get('amenity'),
                    'tags': tags
                })

            return pois

        except Exception as e:
            print(f"Error querying Overpass API: {e}")
            return []

    def _enrich_poi_data(self, poi):
        """
        Enrich POI with additional data from Wikipedia/Wikidata
        """
        # Check if POI has Wikipedia tag
        wikipedia = poi.get('tags', {}).get('wikipedia') or poi.get('tags', {}).get('wikidata')

        if wikipedia:
            # Fetch summary from Wikipedia
            poi['wikipedia'] = wikipedia
            poi['has_wikipedia'] = True
        else:
            poi['has_wikipedia'] = False

        # Determine significance level (affects narrative length)
        poi['significance'] = self._determine_significance(poi)

        return poi

    def _determine_significance(self, poi):
        """
        Determine how significant/interesting a POI is
        Returns: 'high', 'medium', or 'low'
        This affects narrative length (2 min vs 30 sec)
        """
        tags = poi.get('tags', {})

        # High significance: major historic sites, museums, cathedrals
        high_significance_types = ['cathedral', 'museum', 'castle', 'palace', 'monument']
        medium_significance_types = ['church', 'theatre', 'library', 'memorial', 'historic']

        poi_type = poi.get('type', '').lower()

        # Check building type
        building = tags.get('building', '').lower()

        if any(t in poi_type or t in building for t in high_significance_types):
            return 'high'
        elif any(t in poi_type or t in building for t in medium_significance_types):
            return 'medium'
        elif tags.get('wikipedia') or tags.get('wikidata'):
            return 'medium'  # If it has a Wikipedia entry, it's at least medium
        else:
            return 'low'

    def get_wikipedia_summary(self, poi_name):
        """
        Fetch Wikipedia summary for a POI
        """
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + poi_name.replace(' ', '_')

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get('extract', '')
        except Exception as e:
            print(f"Error fetching Wikipedia summary: {e}")
            return None
