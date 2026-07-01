"""
VibeWear AI - Weather Service
=============================
Handles weather API integration and caching for outfit recommendations.
"""

import requests
import json
from datetime import datetime, timedelta
from models import WeatherCache, db
from config import WEATHER_API_KEY, WEATHER_API_URL


class WeatherService:
    """
    Weather Service Class
    =====================
    Provides weather data for location-based outfit recommendations.
    Uses caching to minimize API calls.
    """
    
    # Weather condition mappings
    CONDITION_MAP = {
        'clear': 'sunny',
        'clouds': 'cloudy',
        'rain': 'rainy',
        'drizzle': 'rainy',
        'thunderstorm': 'stormy',
        'snow': 'snowy',
        'mist': 'foggy',
        'fog': 'foggy',
        'haze': 'foggy'
    }
    
    def __init__(self):
        self.api_key = WEATHER_API_KEY
        self.api_url = WEATHER_API_URL
    
    def get_weather(self, location=None, lat=None, lon=None, use_cache=True):
        """
        Get weather data for a location or coordinates.
        
        Args:
            location: City name
            lat: Latitude
            lon: Longitude
            use_cache: Whether to use cached data
        
        Returns:
            dict: Weather data or None if error
        """
        cache_key = location if location else f"{lat},{lon}"
        
        # Check cache first
        if use_cache and cache_key:
            cached = self._get_cached_weather(cache_key)
            if cached:
                return cached
        
        # Make API request
        weather_data = self._fetch_weather_from_api(location, lat, lon)
        
        # Cache the result
        if weather_data and cache_key:
            self._cache_weather(cache_key, weather_data)
        
        return weather_data
    
    def _fetch_weather_from_api(self, location=None, lat=None, lon=None):
        """Fetch weather data from Open-Meteo API."""
        try:
            # If location name is not provided but we have coords, call it 'Current Location'
            location_name = location if location else ("Current Location" if (lat is not None and lon is not None) else "Unknown Location")
            country_code = ""
            
            # 1. Geocoding (if lat/lon not provided)
            if lat is None or lon is None:
                if not location:
                    return None
                
                geo_url = "https://geocoding-api.open-meteo.com/v1/search"
                geo_params = {
                    'name': location,
                    'count': 1,
                    'language': 'en',
                    'format': 'json'
                }
                geo_resp = requests.get(geo_url, params=geo_params, timeout=5)
                if geo_resp.status_code == 200:
                    geo_data = geo_resp.json()
                    if geo_data.get('results') and len(geo_data['results']) > 0:
                        result = geo_data['results'][0]
                        lat = result['latitude']
                        lon = result['longitude']
                        location_name = result.get('name', location_name)
                        country_code = result.get('country_code', country_code)
                    else:
                        print(f"Geocoding found no results for {location}")
                        return None
                else:
                    print(f"Geocoding API error: {geo_resp.status_code}")
                    return None

            # 2. Weather Forecast
            api_url = "https://api.open-meteo.com/v1/forecast"
            params = {
                'latitude': lat,
                'longitude': lon,
                'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m',
                'hourly': 'temperature_2m,relative_humidity_2m,dew_point_2m,apparent_temperature,precipitation,precipitation_probability',
                'timezone': 'auto'
            }
            
            response = requests.get(api_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                data['location_name'] = location_name
                data['country_code'] = country_code
                return self._parse_weather_data(data)
            else:
                print(f"Weather API error: {response.status_code}")
                return None
                
        except requests.RequestException as e:
            print(f"Weather API request failed: {e}")
            return None

    def _parse_weather_data(self, data):
        """Parse raw Open-Meteo API response into structured format."""
        current = data.get('current', {})
        weather_code = current.get('weather_code', 0)
        
        condition = 'sunny'
        description = 'Clear sky'
        icon_code = '01d'
        
        if weather_code in [1, 2, 3]:
            condition = 'cloudy'
            description = 'Partly cloudy or overcast'
            icon_code = '03d'
        elif weather_code in [45, 48]:
            condition = 'foggy'
            description = 'Foggy'
            icon_code = '50d'
        elif weather_code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82]:
            condition = 'rainy'
            description = 'Rain or drizzle'
            icon_code = '09d'
        elif weather_code in [71, 73, 75, 77, 85, 86]:
            condition = 'snowy'
            description = 'Snow'
            icon_code = '13d'
        elif weather_code in [95, 96, 99]:
            condition = 'stormy'
            description = 'Thunderstorm'
            icon_code = '11d'
            
        return {
            'location': data.get('location_name', 'Unknown'),
            'country': data.get('country_code', ''),
            'temperature': round(current.get('temperature_2m', 20)),
            'feels_like': round(current.get('apparent_temperature', 20)),
            'humidity': current.get('relative_humidity_2m', 50),
            'pressure': 1013,
            'condition': condition,
            'description': description,
            'icon': icon_code,
            'icon_url': self.get_weather_icon_url(icon_code),
            'wind_speed': current.get('wind_speed_10m', 0),
            'visibility': 10000,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def _get_cached_weather(self, location):
        """Get cached weather data if not expired."""
        cache = WeatherCache.query.filter_by(location=location).first()
        if cache and not cache.is_expired():
            data = cache.get_data()
            # Force a refresh if the cached data contains the granular area names we want to remove
            if data and ("Model Town" in data.get('location', '') or "Tehsil" in data.get('location', '')):
                return None
            return data
        return None
    
    def _cache_weather(self, location, data):
        """Cache weather data for 30 minutes."""
        # Remove old cache
        WeatherCache.query.filter_by(location=location).delete()
        
        # Create new cache entry
        expires_at = datetime.utcnow() + timedelta(minutes=30)
        cache = WeatherCache(
            location=location,
            data=json.dumps(data),
            expires_at=expires_at
        )
        db.session.add(cache)
        db.session.commit()
    
    def _get_mock_weather(self, location):
        """Return mock weather data for demo purposes."""
        import random
        
        conditions = ['sunny', 'cloudy', 'rainy', 'snowy']
        condition = random.choice(conditions)
        
        # Temperature based on condition
        if condition == 'sunny':
            temp = random.randint(20, 35)
        elif condition == 'cloudy':
            temp = random.randint(15, 25)
        elif condition == 'rainy':
            temp = random.randint(10, 20)
        else:  # snowy
            temp = random.randint(-5, 5)
        
        return {
            'location': location,
            'country': 'US',
            'temperature': temp,
            'feels_like': temp - 2,
            'humidity': random.randint(40, 80),
            'pressure': 1013,
            'condition': condition,
            'description': f'{condition} weather',
            'icon': '01d',
            'wind_speed': random.uniform(2, 15),
            'visibility': 10000,
            'timestamp': datetime.utcnow().isoformat(),
            'is_mock': True
        }
    
    def get_weather_category(self, temperature, condition):
        """
        Categorize weather for outfit recommendations.
        
        Returns:
            str: Weather category (hot, warm, mild, cold, freezing)
        """
        if temperature >= 25:
            return 'hot'
        elif temperature >= 18:
            return 'warm'
        elif temperature >= 10:
            return 'mild'
        elif temperature >= 0:
            return 'cold'
        else:
            return 'freezing'
    
    def get_weather_icon_url(self, icon_code):
        """Get URL for weather icon."""
        return f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
    
    def get_clothing_advice(self, weather_data):
        """
        Get clothing advice based on weather.
        
        Args:
            weather_data: Weather data dictionary
        
        Returns:
            dict: Clothing recommendations
        """
        temp = weather_data['temperature']
        condition = weather_data['condition']
        category = self.get_weather_category(temp, condition)
        
        advice = {
            'hot': {
                'message': 'It\'s hot outside! Wear light, breathable fabrics.',
                'recommendations': ['t-shirt', 'shorts', 'sandals', 'sunglasses'],
                'avoid': ['heavy jackets', 'wool sweaters', 'boots']
            },
            'warm': {
                'message': 'Pleasant weather! Perfect for casual outfits.',
                'recommendations': ['shirt', 'jeans', 'sneakers', 'light jacket'],
                'avoid': ['heavy coats', 'thick sweaters']
            },
            'mild': {
                'message': 'Mild temperature. Layering is recommended.',
                'recommendations': ['long sleeve', 'pants', 'light jacket', 'sneakers'],
                'avoid': ['shorts', 'tank tops']
            },
            'cold': {
                'message': 'It\'s cold! Dress warmly with layers.',
                'recommendations': ['sweater', 'coat', 'boots', 'scarf'],
                'avoid': ['shorts', 'sandals', 'thin fabrics']
            },
            'freezing': {
                'message': 'Freezing temperatures! Bundle up properly.',
                'recommendations': ['heavy coat', 'sweater', 'boots', 'gloves', 'hat'],
                'avoid': ['any light clothing', 'open footwear']
            }
        }
        
        # Add weather condition specific advice
        if condition == 'rainy':
            advice[category]['recommendations'].append('raincoat')
            advice[category]['recommendations'].append('umbrella')
        elif condition == 'snowy':
            advice[category]['recommendations'].append('waterproof boots')
        
        return advice.get(category, advice['mild'])


# Singleton instance
weather_service = WeatherService()