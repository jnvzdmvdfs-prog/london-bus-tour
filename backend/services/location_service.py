from geopy.distance import geodesic
import math

class LocationService:
    """Service for location-based calculations"""

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two GPS coordinates in meters
        """
        return geodesic((lat1, lon1), (lat2, lon2)).meters

    def calculate_eta(self, current_lat, current_lon, target_lat, target_lon, speed_mps=5.0):
        """
        Calculate estimated time of arrival in seconds
        speed_mps: speed in meters per second (default ~18 km/h typical bus speed in traffic)
        """
        distance = self.calculate_distance(current_lat, current_lon, target_lat, target_lon)
        if speed_mps <= 0:
            speed_mps = 5.0  # fallback to default
        return distance / speed_mps

    def calculate_bearing(self, lat1, lon1, lat2, lon2):
        """
        Calculate bearing/direction from point 1 to point 2
        Returns bearing in degrees (0-360)
        """
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lon = math.radians(lon2 - lon1)

        x = math.sin(delta_lon) * math.cos(lat2_rad)
        y = math.cos(lat1_rad) * math.sin(lat2_rad) - \
            math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(delta_lon)

        bearing = math.atan2(x, y)
        bearing = math.degrees(bearing)
        bearing = (bearing + 360) % 360

        return bearing

    def determine_direction(self, bearing):
        """
        Convert bearing to user-friendly direction (left, right, ahead)
        Assuming user is facing forward on bus
        """
        # Normalize bearing relative to bus direction
        # 0-45: ahead right, 45-135: right, 135-225: behind, 225-315: left, 315-360: ahead left
        if 315 <= bearing or bearing < 45:
            return "ahead"
        elif 45 <= bearing < 135:
            return "on your right"
        elif 135 <= bearing < 225:
            return "behind you"
        else:  # 225 <= bearing < 315
            return "on your left"
