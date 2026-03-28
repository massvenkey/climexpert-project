import requests
import json
import hashlib
from datetime import datetime
import pytz
import os

class WeatherAPI:
    def __init__(self):
        self.users_file = "users.json"
        self.weather_codes = {
            0: {"desc": "Clear sky", "emoji": "☀️", "icon": "sun"},
            1: {"desc": "Mainly clear", "emoji": "🌤️", "icon": "partly-sunny"},
            2: {"desc": "Partly cloudy", "emoji": "⛅", "icon": "partly-cloudy"},
            3: {"desc": "Overcast", "emoji": "☁️", "icon": "cloudy"},
            45: {"desc": "Fog", "emoji": "🌫️", "icon": "fog"},
            48: {"desc": "Depositing rime fog", "emoji": "🌁", "icon": "fog"},
            51: {"desc": "Light drizzle", "emoji": "🌦️", "icon": "drizzle"},
            53: {"desc": "Moderate drizzle", "emoji": "🌦️", "icon": "drizzle"},
            55: {"desc": "Dense drizzle", "emoji": "🌦️", "icon": "drizzle"},
            56: {"desc": "Light freezing drizzle", "emoji": "🌨️", "icon": "snow"},
            57: {"desc": "Dense freezing drizzle", "emoji": "🌨️", "icon": "snow"},
            61: {"desc": "Slight rain", "emoji": "🌧️", "icon": "rain"},
            63: {"desc": "Moderate rain", "emoji": "🌧️", "icon": "rain"},
            65: {"desc": "Heavy rain", "emoji": "🌧️", "icon": "heavy-rain"},
            66: {"desc": "Light freezing rain", "emoji": "🌨️", "icon": "snow"},
            67: {"desc": "Heavy freezing rain", "emoji": "🌨️", "icon": "snow"},
            71: {"desc": "Slight snow fall", "emoji": "🌨️", "icon": "snow"},
            73: {"desc": "Moderate snow fall", "emoji": "🌨️", "icon": "snow"},
            75: {"desc": "Heavy snow fall", "emoji": "❄️", "icon": "heavy-snow"},
            77: {"desc": "Snow grains", "emoji": "🌨️", "icon": "snow"},
            80: {"desc": "Slight rain showers", "emoji": "🌦️", "icon": "rain"},
            81: {"desc": "Moderate rain showers", "emoji": "🌧️", "icon": "rain"},
            82: {"desc": "Violent rain showers", "emoji": "⛈️", "icon": "thunderstorm"},
            85: {"desc": "Slight snow showers", "emoji": "🌨️", "icon": "snow"},
            86: {"desc": "Heavy snow showers", "emoji": "❄️", "icon": "heavy-snow"},
            95: {"desc": "Thunderstorm", "emoji": "⛈️", "icon": "thunderstorm"},
            96: {"desc": "Thunderstorm with slight hail", "emoji": "🌩️", "icon": "thunderstorm"},
            99: {"desc": "Thunderstorm with heavy hail", "emoji": "🌩️", "icon": "thunderstorm"}
        }
        self.ensure_users_file()
        
    def ensure_users_file(self):
        """Create users.json file if it doesn't exist"""
        if not os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'w') as f:
                    json.dump({}, f, indent=2)
                print(f"✅ Created {self.users_file}")
            except Exception as e:
                print(f"❌ Error creating {self.users_file}: {e}")
        
    def load_users(self):
        """Load users from JSON file"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, "r", encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        return json.loads(content)
            return {}
        except (json.JSONDecodeError, FileNotFoundError) as e:
            print(f"⚠️ Error loading users: {e}")
            return {}
        except Exception as e:
            print(f"❌ Unexpected error loading users: {e}")
            return {}

    def save_users(self, users):
        """Save users to JSON file"""
        try:
            with open(self.users_file, "w", encoding='utf-8') as f:
                json.dump(users, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Error saving users: {e}")
            return False

    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def validate_username(self, username):
        """Validate username requirements"""
        if not username:
            return False, "Username is required"
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        if not username.replace('_', '').replace('-', '').isalnum():
            return False, "Username can only contain letters, numbers, underscore, and hyphen"
        return True, "Valid username"

    def validate_password(self, password):
        """Validate password requirements"""
        if not password:
            return False, "Password is required"
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"
        if len(password) > 128:
            return False, "Password must be less than 128 characters"
        return True, "Valid password"

    def register_user(self, username, password):
        """Register a new user with validation"""
        try:
            # Validate input
            username = username.strip() if username else ""
            
            # Username validation
            is_valid, message = self.validate_username(username)
            if not is_valid:
                return False, message
                
            # Password validation  
            is_valid, message = self.validate_password(password)
            if not is_valid:
                return False, message
            
            # Load existing users
            users = self.load_users()
            
            # Check if username already exists (case insensitive)
            for existing_user in users.keys():
                if existing_user.lower() == username.lower():
                    return False, "Username already exists"
            
            # Hash password and save user
            users[username] = {
                'password': self.hash_password(password),
                'created_at': datetime.now().isoformat(),
                'login_count': 0,
                'last_login': None
            }
            
            if self.save_users(users):
                print(f"✅ User '{username}' registered successfully")
                return True, "Registration successful"
            else:
                return False, "Failed to save user data"
                
        except Exception as e:
            print(f"❌ Registration error: {e}")
            return False, "Registration failed due to server error"

    def authenticate_user(self, username, password):
        """Authenticate user login"""
        try:
            if not username or not password:
                return False, "Username and password are required"
                
            users = self.load_users()
            
            # Find user (case insensitive)
            user_data = None
            actual_username = None
            for stored_username, data in users.items():
                if stored_username.lower() == username.lower():
                    user_data = data
                    actual_username = stored_username
                    break
            
            if not user_data:
                return False, "Invalid username or password"
            
            # Check password
            password_hash = user_data.get('password') if isinstance(user_data, dict) else user_data
            if password_hash == self.hash_password(password):
                # Update login statistics
                if isinstance(user_data, dict):
                    user_data['login_count'] = user_data.get('login_count', 0) + 1
                    user_data['last_login'] = datetime.now().isoformat()
                    users[actual_username] = user_data
                    self.save_users(users)
                
                print(f"✅ User '{actual_username}' authenticated successfully")
                return True, "Authentication successful"
            else:
                return False, "Invalid username or password"
                
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False, "Authentication failed due to server error"

    def get_coordinates(self, city):
        """Get coordinates for a city using improved search and validation"""
        try:
            # Clean and validate city input
            city = city.strip()
            if not city:
                return None
                
            # First try: Direct search with Nominatim
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                "q": city,
                "format": "json", 
                "limit": 5,  # Get multiple results to choose the best one
                "accept-language": "en",
                "addressdetails": 1,  # Get detailed address information
                "countrycodes": "",  # Allow all countries
                "dedupe": 1  # Remove duplicates
            }
            headers = {
                "User-Agent": "ClimeXpert/2.0 (Weather App)",
                "Accept": "application/json"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                # Try alternative search format
                params["q"] = f"{city}, city"
                response = requests.get(url, params=params, headers=headers, timeout=15)
                data = response.json()
            
            if not data:
                return None
            
            # Select the best result based on importance and place type
            best_result = None
            for item in data:
                place_type = item.get("type", "").lower()
                importance = float(item.get("importance", 0))
                
                # Prefer cities, towns, villages over other locations
                preferred_types = ["city", "town", "village", "municipality", "administrative"]
                
                if any(ptype in place_type for ptype in preferred_types):
                    if best_result is None or importance > float(best_result.get("importance", 0)):
                        best_result = item
                elif best_result is None:
                    best_result = item
            
            if not best_result:
                best_result = data[0]
            
            # Extract address details with better parsing
            address = best_result.get("address", {})
            
            # Get country code with fallback logic
            country_code = (
                address.get("country_code") or
                address.get("ISO3166-1-Alpha-2", "").lower() or
                self.extract_country_from_display_name(best_result.get("display_name", ""))
            )
            
            if not country_code:
                country_code = "unknown"
            
            country_code = country_code.lower()
            
            # Enhanced country flag mapping with more comprehensive coverage
            flag_map = self.get_comprehensive_flag_mapping()
            
            # Extract location details with better fallbacks
            city_name = (
                address.get("city") or
                address.get("town") or
                address.get("village") or
                address.get("municipality") or
                best_result.get("name", city)
            )
            
            state_name = (
                address.get("state") or
                address.get("region") or
                address.get("province") or
                address.get("county") or
                ""
            )
            
            country_name = address.get("country", "Unknown")
            
            return {
                "lat": float(best_result["lat"]),
                "lon": float(best_result["lon"]),
                "display_name": best_result.get("display_name", city),
                "country_flag": flag_map.get(country_code, "🌍"),
                "city": city_name,
                "country": country_name,
                "state": state_name,
                "country_code": country_code,
                "place_type": best_result.get("type", "unknown"),
                "importance": best_result.get("importance", 0)
            }
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error getting coordinates: {e}")
            return None
        except Exception as e:
            print(f"❌ Error getting coordinates: {e}")
            return None

    def extract_country_from_display_name(self, display_name):
        """Extract country code from display name as fallback"""
        try:
            # Common country mappings based on display name patterns
            country_patterns = {
                "United States": "us", "USA": "us", "US": "us",
                "United Kingdom": "gb", "UK": "gb", "Great Britain": "gb",
                "Germany": "de", "Deutschland": "de",
                "France": "fr", "République française": "fr",
                "Italy": "it", "Italia": "it",
                "Spain": "es", "España": "es",
                "India": "in", "भारत": "in",
                "China": "cn", "中国": "cn",
                "Japan": "jp", "日本": "jp",
                "Canada": "ca",
                "Australia": "au",
                "Brazil": "br", "Brasil": "br",
                "Russia": "ru", "Россия": "ru",
                "Netherlands": "nl", "Nederland": "nl",
            }
            
            display_lower = display_name.lower()
            for country, code in country_patterns.items():
                if country.lower() in display_lower:
                    return code
                    
            return None
        except:
            return None

    def get_comprehensive_flag_mapping(self):
        """Get comprehensive country code to flag emoji mapping"""
        return {
            "ad": "🇦🇩", "ae": "🇦🇪", "af": "🇦🇫", "ag": "🇦🇬", "ai": "🇦🇮",
            "al": "🇦🇱", "am": "🇦🇲", "ao": "🇦🇴", "aq": "🇦🇶", "ar": "🇦🇷",
            "as": "🇦🇸", "at": "🇦🇹", "au": "🇦🇺", "aw": "🇦🇼", "ax": "🇦🇽",
            "az": "🇦🇿", "ba": "🇧🇦", "bb": "🇧🇧", "bd": "🇧🇩", "be": "🇧🇪",
            "bf": "🇧🇫", "bg": "🇧🇬", "bh": "🇧🇭", "bi": "🇧🇮", "bj": "🇧🇯",
            "bl": "🇧🇱", "bm": "🇧🇲", "bn": "🇧🇳", "bo": "🇧🇴", "bq": "🇧🇶",
            "br": "🇧🇷", "bs": "🇧🇸", "bt": "🇧🇹", "bv": "🇧🇻", "bw": "🇧🇼",
            "by": "🇧🇾", "bz": "🇧🇿", "ca": "🇨🇦", "cc": "🇨🇨", "cd": "🇨🇩",
            "cf": "🇨🇫", "cg": "🇨🇬", "ch": "🇨🇭", "ci": "🇨🇮", "ck": "🇨🇰",
            "cl": "🇨🇱", "cm": "🇨🇲", "cn": "🇨🇳", "co": "🇨🇴", "cr": "🇨🇷",
            "cu": "🇨🇺", "cv": "🇨🇻", "cw": "🇨🇼", "cx": "🇨🇽", "cy": "🇨🇾",
            "cz": "🇨🇿", "de": "🇩🇪", "dj": "🇩🇯", "dk": "🇩🇰", "dm": "🇩🇲",
            "do": "🇩🇴", "dz": "🇩🇿", "ec": "🇪🇨", "ee": "🇪🇪", "eg": "🇪🇬",
            "eh": "🇪🇭", "er": "🇪🇷", "es": "🇪🇸", "et": "🇪🇹", "fi": "🇫🇮",
            "fj": "🇫🇯", "fk": "🇫🇰", "fm": "🇫🇲", "fo": "🇫🇴", "fr": "🇫🇷",
            "ga": "🇬🇦", "gb": "🇬🇧", "gd": "🇬🇩", "ge": "🇬🇪", "gf": "🇬🇫",
            "gg": "🇬🇬", "gh": "🇬🇭", "gi": "🇬🇮", "gl": "🇬🇱", "gm": "🇬🇲",
            "gn": "🇬🇳", "gp": "🇬🇵", "gq": "🇬🇶", "gr": "🇬🇷", "gs": "🇬🇸",
            "gt": "🇬🇹", "gu": "🇬🇺", "gw": "🇬🇼", "gy": "🇬🇾", "hk": "🇭🇰",
            "hm": "🇭🇲", "hn": "🇭🇳", "hr": "🇭🇷", "ht": "🇭🇹", "hu": "🇭🇺",
            "id": "🇮🇩", "ie": "🇮🇪", "il": "🇮🇱", "im": "🇮🇲", "in": "🇮🇳",
            "io": "🇮🇴", "iq": "🇮🇶", "ir": "🇮🇷", "is": "🇮🇸", "it": "🇮🇹",
            "je": "🇯🇪", "jm": "🇯🇲", "jo": "🇯🇴", "jp": "🇯🇵", "ke": "🇰🇪",
            "kg": "🇰🇬", "kh": "🇰🇭", "ki": "🇰🇮", "km": "🇰🇲", "kn": "🇰🇳",
            "kp": "🇰🇵", "kr": "🇰🇷", "kw": "🇰🇼", "ky": "🇰🇾", "kz": "🇰🇿",
            "la": "🇱🇦", "lb": "🇱🇧", "lc": "🇱🇨", "li": "🇱🇮", "lk": "🇱🇰",
            "lr": "🇱🇷", "ls": "🇱🇸", "lt": "🇱🇹", "lu": "🇱🇺", "lv": "🇱🇻",
            "ly": "🇱🇾", "ma": "🇲🇦", "mc": "🇲🇨", "md": "🇲🇩", "me": "🇲🇪",
            "mf": "🇲🇫", "mg": "🇲🇬", "mh": "🇲🇭", "mk": "🇲🇰", "ml": "🇲🇱",
            "mm": "🇲🇲", "mn": "🇲🇳", "mo": "🇲🇴", "mp": "🇲🇵", "mq": "🇲🇶",
            "mr": "🇲🇷", "ms": "🇲🇸", "mt": "🇲🇹", "mu": "🇲🇺", "mv": "🇲🇻",
            "mw": "🇲🇼", "mx": "🇲🇽", "my": "🇲🇾", "mz": "🇲🇿", "na": "🇳🇦",
            "nc": "🇳🇨", "ne": "🇳🇪", "nf": "🇳🇫", "ng": "🇳🇬", "ni": "🇳🇮",
            "nl": "🇳🇱", "no": "🇳🇴", "np": "🇳🇵", "nr": "🇳🇷", "nu": "🇳🇺",
            "nz": "🇳🇿", "om": "🇴🇲", "pa": "🇵🇦", "pe": "🇵🇪", "pf": "🇵🇫",
            "pg": "🇵🇬", "ph": "🇵🇭", "pk": "🇵🇰", "pl": "🇵🇱", "pm": "🇵🇲",
            "pn": "🇵🇳", "pr": "🇵🇷", "ps": "🇵🇸", "pt": "🇵🇹", "pw": "🇵🇼",
            "py": "🇵🇾", "qa": "🇶🇦", "re": "🇷🇪", "ro": "🇷🇴", "rs": "🇷🇸",
            "ru": "🇷🇺", "rw": "🇷🇼", "sa": "🇸🇦", "sb": "🇸🇧", "sc": "🇸🇨",
            "sd": "🇸🇩", "se": "🇸🇪", "sg": "🇸🇬", "sh": "🇸🇭", "si": "🇸🇮",
            "sj": "🇸🇯", "sk": "🇸🇰", "sl": "🇸🇱", "sm": "🇸🇲", "sn": "🇸🇳",
            "so": "🇸🇴", "sr": "🇸🇷", "ss": "🇸🇸", "st": "🇸🇹", "sv": "🇸🇻",
            "sx": "🇸🇽", "sy": "🇸🇾", "sz": "🇸🇿", "tc": "🇹🇨", "td": "🇹🇩",
            "tf": "🇹🇫", "tg": "🇹🇬", "th": "🇹🇭", "tj": "🇹🇯", "tk": "🇹🇰",
            "tl": "🇹🇱", "tm": "🇹🇲", "tn": "🇹🇳", "to": "🇹🇴", "tr": "🇹🇷",
            "tt": "🇹🇹", "tv": "🇹🇻", "tw": "🇹🇼", "tz": "🇹🇿", "ua": "🇺🇦",
            "ug": "🇺🇬", "um": "🇺🇲", "us": "🇺🇸", "uy": "🇺🇾", "uz": "🇺🇿",
            "va": "🇻🇦", "vc": "🇻🇨", "ve": "🇻🇪", "vg": "🇻🇬", "vi": "🇻🇮",
            "vn": "🇻🇳", "vu": "🇻🇺", "wf": "🇼🇫", "ws": "🇼🇸", "ye": "🇾🇪",
            "yt": "🇾🇹", "za": "🇿🇦", "zm": "🇿🇲", "zw": "🇿🇼", "unknown": "🌍"
        }

    def get_weather(self, lat, lon):
        """Get weather data from Open-Meteo API with improved temperature accuracy"""
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m", 
                    "apparent_temperature",
                    "is_day",
                    "precipitation",
                    "weather_code",
                    "cloud_cover",
                    "pressure_msl",
                    "wind_speed_10m",
                    "wind_direction_10m"
                ],
                "hourly": [
                    "temperature_2m", 
                    "weather_code", 
                    "wind_speed_10m", 
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "precipitation_probability",
                    "precipitation",
                    "cloud_cover",
                    "pressure_msl",
                    "visibility"
                ],
                "daily": [
                    "temperature_2m_max", 
                    "temperature_2m_min", 
                    "weather_code", 
                    "sunrise", 
                    "sunset",
                    "wind_speed_10m_max",
                    "uv_index_max",
                    "precipitation_sum",
                    "precipitation_probability_max"
                ],
                "timezone": "auto",
                "forecast_days": 7,
                "temperature_unit": "celsius",
                "wind_speed_unit": "kmh",
                "precipitation_unit": "mm",
                "timeformat": "iso8601",
                "past_days": 0
            }
            
            response = requests.get(url, params=params, timeout=20)
            response.raise_for_status()
            data = response.json()
            
            # Enhanced error checking
            if "error" in data:
                print(f"❌ Weather API error: {data['error']}")
                return None
            
            # Verify we have the required data
            if not data.get("current") or not data.get("hourly") or not data.get("daily"):
                print("❌ Weather API returned incomplete data")
                return None
                
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error fetching weather: {e}")
            return None
        except Exception as e:
            print(f"❌ Error fetching weather data: {e}")
            return None

    def get_weather_info(self, code):
        """Get weather description and emoji for weather code"""
        return self.weather_codes.get(int(code), {
            "desc": f"Unknown weather ({code})", 
            "emoji": "❓", 
            "icon": "unknown"
        })

    def get_recommendations(self, temp, weather_code, wind=0, humidity=0, time_of_day="day"):
        """Get dynamic, weather-specific recommendations"""
        import random
        
        # Base recommendations by temperature with variety
        temp_wear_options = {
            "extreme_cold": [
                ["Arctic parka", "Thermal layers", "Snow boots", "Face mask"],
                ["Down jacket", "Wool underlayers", "Insulated boots", "Winter gloves"],
                ["Heavy coat", "Multiple layers", "Warm boots", "Scarf & hat"]
            ],
            "very_cold": [
                ["Winter coat", "Warm sweater", "Insulated boots", "Gloves"],
                ["Puffer jacket", "Thermal shirt", "Snow boots", "Wool hat"],
                ["Heavy jacket", "Long underwear", "Winter boots", "Mittens"]
            ],
            "cold": [
                ["Warm jacket", "Jeans", "Closed shoes", "Light scarf"],
                ["Coat", "Long pants", "Boots", "Beanie"],
                ["Hoodie", "Warm clothes", "Sneakers", "Light gloves"]
            ],
            "cool": [
                ["Light jacket", "Long sleeves", "Comfortable shoes", "Optional sweater"],
                ["Cardigan", "Pants", "Casual shoes", "Light layers"],
                ["Windbreaker", "Jeans", "Sneakers", "Thin jacket"]
            ],
            "mild": [
                ["T-shirt", "Light pants", "Sneakers", "Optional jacket"],
                ["Casual shirt", "Comfortable clothes", "Walking shoes", "Light layer"],
                ["Short sleeves", "Jeans", "Casual shoes", "Minimal layers"]
            ],
            "warm": [
                ["Light shirt", "Shorts", "Sandals", "Sun hat"],
                ["Tank top", "Light pants", "Breathable shoes", "Sunglasses"],
                ["Cotton clothes", "Comfortable shorts", "Open shoes", "Cap"]
            ],
            "hot": [
                ["Minimal clothing", "Shorts", "Flip-flops", "Wide hat"],
                ["Loose shirt", "Light shorts", "Sandals", "Sun protection"],
                ["Breathable fabric", "Minimal layers", "Ventilated shoes", "Shade gear"]
            ]
        }
        
        temp_activity_options = {
            "extreme_cold": [
                ["Stay indoors", "Hot drinks", "Board games", "Reading"],
                ["Indoor exercise", "Warm activities", "Cozy hobbies", "Heat up space"],
                ["Emergency prep", "Short errands only", "Indoor entertainment", "Warm up"]
            ],
            "very_cold": [
                ["Indoor activities", "Shopping malls", "Museums", "Cafes"],
                ["Brief outdoor walks", "Indoor sports", "Hot beverages", "Warm places"],
                ["Library visits", "Indoor dining", "Heated venues", "Quick errands"]
            ],
            "cold": [
                ["Brisk walking", "Indoor exercise", "Coffee shops", "Bundled activities"],
                ["Short hikes", "Indoor climbing", "Warm restaurants", "Brief outdoor time"],
                ["Mall walking", "Indoor pools", "Heated activities", "Layer up outside"]
            ],
            "cool": [
                ["Walking", "Light hiking", "Outdoor cafes", "Sightseeing"],
                ["Cycling", "Park visits", "Outdoor markets", "Photography"],
                ["Jogging", "Nature walks", "Outdoor sports", "Fresh air activities"]
            ],
            "mild": [
                ["Hiking", "Cycling", "Picnics", "Outdoor sports"],
                ["Beach walks", "Park activities", "Outdoor dining", "Sports"],
                ["Running", "Outdoor yoga", "Gardening", "Walking tours"]
            ],
            "warm": [
                ["Swimming", "Beach time", "Water sports", "Outdoor dining"],
                ["Pool activities", "Light hiking", "Outdoor festivals", "Ice cream"],
                ["Water parks", "Boat trips", "Outdoor concerts", "Shade activities"]
            ],
            "hot": [
                ["Water activities", "Indoor venues", "Early morning walks", "Cooling off"],
                ["Swimming pools", "Air-conditioned places", "Minimal sun", "Hydration focus"],
                ["Beach early/late", "Indoor shopping", "Cool drinks", "Shade seeking"]
            ]
        }
        
        temp_food_options = {
            "extreme_cold": [
                ["Hot soup", "Warm tea", "Hearty stew", "Hot chocolate"],
                ["Warm bread", "Hot coffee", "Comfort food", "Spiced drinks"],
                ["Hot meals", "Warming spices", "Hot beverages", "Energy foods"]
            ],
            "very_cold": [
                ["Warm drinks", "Hot meals", "Comfort food", "Warming spices"],
                ["Hot chocolate", "Soup", "Warm pastries", "Hot coffee"],
                ["Hearty food", "Hot tea", "Warm snacks", "Cozy meals"]
            ],
            "cold": [
                ["Hot beverages", "Warm food", "Seasonal soup", "Hot drinks"],
                ["Coffee", "Warm meals", "Hot snacks", "Comfort drinks"],
                ["Hot tea", "Warm bread", "Cozy food", "Heated meals"]
            ],
            "cool": [
                ["Warm drinks", "Balanced meals", "Light soup", "Hot coffee"],
                ["Herbal tea", "Seasonal food", "Warm snacks", "Regular meals"],
                ["Light warm food", "Coffee", "Balanced diet", "Comfort drinks"]
            ],
            "mild": [
                ["Fresh fruits", "Light meals", "Water", "Balanced diet"],
                ["Seasonal produce", "Regular meals", "Hydration", "Fresh food"],
                ["Light snacks", "Fresh drinks", "Healthy choices", "Moderate portions"]
            ],
            "warm": [
                ["Cold drinks", "Fresh salads", "Light snacks", "Hydrating foods"],
                ["Iced beverages", "Fresh fruit", "Light meals", "Cool treats"],
                ["Cold soup", "Smoothies", "Light food", "Refreshing drinks"]
            ],
            "hot": [
                ["Ice cream", "Cold drinks", "Frozen treats", "Hydrating foods"],
                ["Iced drinks", "Light cold food", "Popsicles", "Water-rich fruits"],
                ["Cold beverages", "Minimal hot food", "Cooling snacks", "Electrolyte drinks"]
            ]
        }
        
        # Determine temperature category
        if temp < -15:
            temp_cat = "extreme_cold"
        elif temp < -5:
            temp_cat = "very_cold"
        elif temp < 5:
            temp_cat = "cold"
        elif temp < 15:
            temp_cat = "cool"
        elif temp < 25:
            temp_cat = "mild"
        elif temp < 32:
            temp_cat = "warm"
        else:
            temp_cat = "hot"
        
        # Select base recommendations with some randomness
        wear = random.choice(temp_wear_options[temp_cat])
        activities = random.choice(temp_activity_options[temp_cat])
        foods = random.choice(temp_food_options[temp_cat])
        
        # Generate dynamic tips based on conditions
        tips = []
        
        # Temperature-specific tips
        if temp < -10:
            tips.extend(["Frostbite risk - cover exposed skin", "Check heating systems", "Limit outdoor exposure"])
        elif temp < 0:
            tips.extend(["Watch for icy conditions", "Dress in layers", "Keep extremities warm"])
        elif temp < 10:
            tips.extend(["Layer for warmth", "Watch for frost", "Good walking weather with layers"])
        elif temp < 20:
            tips.extend(["Perfect weather for activities", "Light layers recommended", "Great for outdoor exercise"])
        elif temp < 30:
            tips.extend(["Stay hydrated", "Use sun protection", "Perfect for water activities"])
        else:
            tips.extend(["Heat exhaustion risk", "Seek shade frequently", "Drink water regularly"])
        
        # Weather-specific modifications
        if weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:  # Rain
            wear = ["Waterproof jacket", "Rain boots", "Umbrella", "Quick-dry clothes"]
            activities = ["Indoor museums", "Shopping centers", "Cafes", "Movie theaters"]
            foods = ["Hot drinks", "Warm soup", "Comfort food", "Indoor dining"]
            tips = ["Carry umbrella", "Drive slowly", "Avoid flood areas"]
            
        elif weather_code in [71, 73, 75, 77, 85, 86]:  # Snow
            wear = ["Snow boots", "Waterproof gloves", "Warm hat", "Insulated coat"]
            activities = ["Snow sports", "Indoor games", "Cozy reading", "Hot chocolate"]
            foods = ["Hot soup", "Warm drinks", "Hearty meals", "Winter comfort food"]
            tips = ["Clear walkways", "Drive carefully", "Check heating"]
            
        elif weather_code in [95, 96, 99]:  # Thunderstorm
            wear = ["Indoor clothes", "Non-metal items", "Rubber shoes", "Stay dry"]
            activities = ["Stay indoors", "Charge devices", "Board games", "Indoor hobbies"]
            foods = ["Non-perishables", "Indoor cooking", "Warm drinks", "Prepared meals"]
            tips = ["Avoid windows", "Unplug electronics", "Stay inside until clear"]
            
        elif weather_code in [45, 48]:  # Fog
            wear = ["Reflective clothing", "Bright colors", "Closed shoes", "Visible layers"]
            activities = ["Indoor activities", "Limited driving", "Close-range activities", "Wait for clearing"]
            foods = ["Regular meals", "Hot drinks", "Comfort food", "Indoor dining"]
            tips = ["Drive with fog lights", "Increase following distance", "Use low beams"]
        
        # Wind-specific adjustments
        if wind > 50:
            tips.append("Extreme wind - avoid outdoor activities")
            wear = ["Secure clothing", "Wind-resistant gear", "Closed shoes", "Tight layers"]
        elif wind > 30:
            tips.append("Very windy - secure loose items")
            if "Wind-resistant jacket" not in wear:
                wear[0] = "Wind-resistant jacket"
        elif wind > 20:
            tips.append("Breezy conditions - great for kites")
        
        # Humidity-specific adjustments
        if humidity > 90:
            tips.append("Very humid - expect muggy conditions")
            if temp > 20:
                wear = ["Breathable cotton", "Moisture-wicking fabric", "Loose clothing", "Ventilated shoes"]
        elif humidity > 75:
            tips.append("Humid conditions - choose breathable fabrics")
        elif humidity < 30:
            tips.append("Low humidity - stay moisturized")
        
        # Time-based modifications
        if time_of_day == "night":
            activities = ["Evening dining", "Night photography", "Stargazing", "Indoor entertainment"]
            if temp > 15:
                foods = ["Light dinner", "Evening snacks", "Cool beverages", "Night treats"]
        
        # Return limited items with variety
        return wear[:4], activities[:4], foods[:4], tips[:3]

    def process_weather_data(self, weather_data, location):
        """Process raw weather data into formatted response with improved accuracy"""
        try:
            # Use the new current weather data structure
            current = weather_data.get("current", {})
            current_temp = current.get("temperature_2m")
            current_wind = current.get("wind_speed_10m", 0)
            current_code = current.get("weather_code")
            current_humidity = current.get("relative_humidity_2m", 50)
            current_feels_like = current.get("apparent_temperature", current_temp)
            
            if current_temp is None or current_code is None:
                return {
                    "success": False,
                    "error": "Invalid current weather data received",
                    "location": location.get('city', 'Unknown') if location else 'Unknown'
                }
            
            weather_info = self.get_weather_info(current_code)
            
            # Get timezone and local time with better handling
            timezone = weather_data.get("timezone", "UTC")
            try:
                if timezone != "UTC":
                    local_time = datetime.now(pytz.timezone(timezone)).strftime("%Y-%m-%d %H:%M:%S")
                else:
                    local_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            except:
                local_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Current recommendations
            wear, activities, foods, tips = self.get_recommendations(
                current_temp, current_code, current_wind, current_humidity
            )

            # Process hourly data (24 hours) with better validation
            hourly_data = []
            hourly = weather_data.get("hourly", {})
            times = hourly.get("time", [])
            temps = hourly.get("temperature_2m", [])
            codes = hourly.get("weather_code", [])
            winds = hourly.get("wind_speed_10m", [])
            humidity_list = hourly.get("relative_humidity_2m", [])
            apparent_temps = hourly.get("apparent_temperature", [])
            precip_prob = hourly.get("precipitation_probability", [])

            for i in range(min(24, len(times), len(temps))):
                try:
                    if i >= len(temps) or temps[i] is None:
                        continue
                        
                    hour_data = {
                        "time": times[i].split("T")[1][:5] if i < len(times) else f"{i:02d}:00",
                        "temp": round(float(temps[i])),
                        "weather": self.get_weather_info(codes[i]) if i < len(codes) and codes[i] is not None else {"desc": "Unknown", "emoji": "❓"},
                        "wind": round(float(winds[i])) if i < len(winds) and winds[i] is not None else 0,
                        "humidity": round(float(humidity_list[i])) if i < len(humidity_list) and humidity_list[i] is not None else 50,
                        "feels_like": round(float(apparent_temps[i])) if i < len(apparent_temps) and apparent_temps[i] is not None else round(float(temps[i])),
                        "rain_chance": round(float(precip_prob[i])) if i < len(precip_prob) and precip_prob[i] is not None else 0
                    }
                    
                    # Determine time of day
                    hour_num = int(hour_data["time"].split(":")[0])
                    time_of_day = "night" if hour_num >= 18 or hour_num <= 6 else "day"
                    
                    # Get hourly recommendations
                    h_wear, h_act, h_food, h_tips = self.get_recommendations(
                        hour_data["temp"], codes[i] if i < len(codes) and codes[i] is not None else 0, 
                        hour_data["wind"], hour_data["humidity"], time_of_day
                    )
                    
                    hour_data["recommendations"] = {
                        "wear": h_wear[0] if h_wear else "Comfortable clothing",
                        "activity": h_act[0] if h_act else "Regular activities",
                        "food": h_food[0] if h_food else "Regular meals",
                        "tip": h_tips[0] if h_tips else "Enjoy the weather"
                    }
                    hourly_data.append(hour_data)
                except (IndexError, ValueError, TypeError) as e:
                    print(f"⚠️ Error processing hour {i}: {e}")
                    continue

            # Process daily data (7 days) with better validation
            daily_data = []
            daily = weather_data.get("daily", {})
            dates = daily.get("time", [])
            min_temps = daily.get("temperature_2m_min", [])
            max_temps = daily.get("temperature_2m_max", [])
            daily_codes = daily.get("weather_code", [])
            sunrises = daily.get("sunrise", [])
            sunsets = daily.get("sunset", [])
            daily_winds = daily.get("wind_speed_10m_max", [])
            uv_indices = daily.get("uv_index_max", [])
            precipitation = daily.get("precipitation_sum", [])

            for i in range(len(dates)):
                try:
                    if (i >= len(min_temps) or min_temps[i] is None or 
                        i >= len(max_temps) or max_temps[i] is None):
                        continue
                        
                    min_temp = float(min_temps[i])
                    max_temp = float(max_temps[i])
                    avg_temp = (min_temp + max_temp) / 2
                    
                    day_data = {
                        "date": dates[i],
                        "min_temp": round(min_temp),
                        "max_temp": round(max_temp),
                        "weather": self.get_weather_info(daily_codes[i]) if i < len(daily_codes) and daily_codes[i] is not None else {"desc": "Unknown", "emoji": "❓"},
                        "sunrise": sunrises[i].split("T")[1][:5] if i < len(sunrises) else "N/A",
                        "sunset": sunsets[i].split("T")[1][:5] if i < len(sunsets) else "N/A",
                        "wind": round(float(daily_winds[i])) if i < len(daily_winds) and daily_winds[i] is not None else 0,
                        "uv_index": round(float(uv_indices[i])) if i < len(uv_indices) and uv_indices[i] is not None else 0,
                        "precipitation": round(float(precipitation[i]), 1) if i < len(precipitation) and precipitation[i] is not None else 0.0
                    }
                    
                    # Get daily recommendations
                    d_wear, d_act, d_food, d_tips = self.get_recommendations(
                        avg_temp, daily_codes[i] if i < len(daily_codes) and daily_codes[i] is not None else 0, day_data["wind"]
                    )
                    
                    day_data["recommendations"] = {
                        "wear": d_wear,
                        "activities": d_act,
                        "foods": d_food,
                        "tips": d_tips
                    }
                    daily_data.append(day_data)
                    
                except (IndexError, ValueError, TypeError) as e:
                    print(f"⚠️ Error processing day {i}: {e}")
                    continue

            # Compile final response
            response_data = {
                "success": True,
                "location": location,
                "local_time": local_time,
                "timezone": timezone,
                "current": {
                    "temperature": round(current_temp),
                    "feels_like": round(current_feels_like),
                    "weather": weather_info,
                    "wind": round(current_wind),
                    "humidity": round(current_humidity),
                    "recommendations": {
                        "wear": wear,
                        "activities": activities,
                        "foods": foods,
                        "tips": tips
                    }
                },
                "hourly": hourly_data,
                "daily": daily_data,
                "stats": {
                    "hourly_count": len(hourly_data),
                    "daily_count": len(daily_data),
                    "processed_at": datetime.now().isoformat()
                }
            }
            
            print(f"✅ Weather data processed successfully for {location.get('city', 'Unknown')}")
            return response_data
            
        except Exception as e:
            print(f"❌ Error processing weather data: {e}")
            return {
                "success": False, 
                "error": f"Failed to process weather data: {str(e)}",
                "location": location.get('city', 'Unknown') if location else 'Unknown'
            }

    def get_user_stats(self):
        """Get user statistics"""
        try:
            users = self.load_users()
            total_users = len(users)
            active_users = sum(1 for user_data in users.values() 
                             if isinstance(user_data, dict) and user_data.get('login_count', 0) > 0)
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "database_exists": os.path.exists(self.users_file)
            }
        except Exception as e:
            print(f"❌ Error getting user stats: {e}")
            return {"total_users": 0, "active_users": 0, "database_exists": False}

# Utility functions for the weather API
def format_temperature(temp):
    """Format temperature with proper unit"""
    return f"{round(temp)}°C"

def format_wind_speed(wind):
    """Format wind speed with proper unit"""
    return f"{round(wind)} km/h"

def format_percentage(value):
    """Format percentage values"""
    return f"{round(value)}%"

def get_weather_emoji(code):
    """Get emoji for weather code (standalone function)"""
    weather_emojis = {
        0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️", 45: "🌫️", 48: "🌁",
        51: "🌦️", 53: "🌦️", 55: "🌦️", 56: "🌨️", 57: "🌨️",
        61: "🌧️", 63: "🌧️", 65: "🌧️", 66: "🌨️", 67: "🌨️",
        71: "🌨️", 73: "🌨️", 75: "❄️", 77: "🌨️",
        80: "🌦️", 81: "🌧️", 82: "⛈️", 85: "🌨️", 86: "❄️",
        95: "⛈️", 96: "🌩️", 99: "🌩️"
    }
    return weather_emojis.get(int(code), "❓")

# Test function for development
def test_weather_api():
    """Test the weather API functionality"""
    api = WeatherAPI()
    
    print("🧪 Testing WeatherAPI...")
    
    # Test user registration
    success, message = api.register_user("testuser", "testpass123")
    print(f"Registration test: {success} - {message}")
    
    # Test user authentication
    success, message = api.authenticate_user("testuser", "testpass123")
    print(f"Authentication test: {success} - {message}")
    
    # Test coordinates
    location = api.get_coordinates("London")
    if location:
        print(f"Location test: {location['display_name']}")
        print(f"Country: {location['country']} ({location['country_code']}) {location['country_flag']}")
        
        # Test weather data
        weather_data = api.get_weather(location["lat"], location["lon"])
        if weather_data:
            processed = api.process_weather_data(weather_data, location)
            if processed.get("success"):
                print("✅ Weather processing test: Success")
                print(f"Current temperature: {processed['current']['temperature']}°C")
            else:
                print("❌ Weather processing test: Failed")
        else:
            print("❌ Weather API test: Failed")
    else:
        print("❌ Location test: Failed")
    
    # Test user stats
    stats = api.get_user_stats()
    print(f"User stats: {stats}")

if __name__ == "__main__":
    test_weather_api()