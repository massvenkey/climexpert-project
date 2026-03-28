from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import requests
from datetime import datetime
import pytz
from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy

# App Setup
app = Flask(__name__, template_folder='templates')
app.secret_key = "supersecretkey123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Weather Functions
def get_recommendations_for_temp(temp):
    """Get recommendations for specific temperature"""
    import random
    
    if temp < 5:
        foods = ["Hot soup", "Warm tea", "Hot chocolate", "Baked potato"]
        wear = ["Heavy coat", "Scarf", "Gloves", "Warm boots"]
        games = ["Video games", "Chess", "Board games", "Card games"]
        activities = ["Reading indoors", "Movies", "Indoor yoga", "Cooking"]
    elif temp < 15:
        foods = ["Hot tea", "Ramen", "Grilled sandwich", "Warm coffee"]
        wear = ["Jacket", "Long pants", "Closed shoes", "Light scarf"]
        games = ["Indoor sports", "Table tennis", "Darts", "Pool"]
        activities = ["Reading", "Museum visit", "Cafe hopping", "Light walk"]
    elif temp < 25:
        foods = ["Fresh fruits", "Salad", "Pasta", "Smoothies"]
        wear = ["T-shirt", "Jeans", "Sneakers", "Light jacket"]
        games = ["Cricket", "Football", "Badminton", "Frisbee"]
        activities = ["Walking", "Cycling", "Hiking", "Picnic"]
    else:
        foods = ["Watermelon", "Cold drinks", "Ice cream", "Fresh juice"]
        wear = ["Shorts", "Tank top", "Sunglasses", "Sandals"]
        games = ["Swimming", "Volleyball", "Beach games", "Water sports"]
        activities = ["Beach walk", "Swimming", "Early morning jog", "Water activities"]
    
    # Add variety with randomization
    return {
        "foods": random.sample(foods, min(3, len(foods))),
        "wear": random.sample(wear, min(4, len(wear))),
        "games": random.sample(games, min(3, len(games))),
        "activities": random.sample(activities, min(4, len(activities)))
    }

def country_flag(code):
    if not code:
        return "🌍"
    try:
        return "".join([chr(127397 + ord(c)) for c in code.upper()])
    except:
        return "🌍"

def weather_description(code):
    mapping = {
        0: ("Clear sky", "☀️"),
        1: ("Mainly clear", "🌤️"),
        2: ("Partly cloudy", "⛅"),
        3: ("Cloudy", "☁️"),
        45: ("Fog", "🌫️"),
        48: ("Depositing rime fog", "🌁"),
        51: ("Light drizzle", "🌦️"),
        53: ("Moderate drizzle", "🌦️"),
        55: ("Dense drizzle", "🌧️"),
        61: ("Slight rain", "🌧️"),
        63: ("Moderate rain", "🌧️"),
        65: ("Heavy rain", "🌧️"),
        71: ("Slight snow", "🌨️"),
        73: ("Moderate snow", "🌨️"),
        75: ("Heavy snow", "❄️"),
        80: ("Rain showers", "🌦️"),
        81: ("Moderate rain showers", "🌧️"),
        82: ("Violent rain showers", "⛈️"),
        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with hail", "🌩️"),
        99: ("Thunderstorm with heavy hail", "🌩️")
    }
    desc, emoji = mapping.get(code, ("Unknown", "❓"))
    return desc, emoji

def get_coordinates(city):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1, "addressdetails": 1}
    headers = {"User-Agent": "ClimeXpert/2.0"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        return data[0] if data else None
    except requests.RequestException as e:
        raise Exception(f"Error getting coordinates: {str(e)}")

def get_weather_data(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ["temperature_2m", "relative_humidity_2m", "weather_code", "wind_speed_10m"],
        "hourly": ["temperature_2m", "relative_humidity_2m", "weathercode", "wind_speed_10m", "apparent_temperature"],
        "daily": ["temperature_2m_max", "temperature_2m_min", "weathercode", "sunrise", "sunset", "wind_speed_10m_max"],
        "timezone": "auto",
        "forecast_days": 7
    }
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        raise Exception(f"Error getting weather data: {str(e)}")

def get_weather_for_city(city):
    print(f"=== Getting weather for: {city} ===")
    
    location = get_coordinates(city)
    if not location:
        raise Exception(f"City '{city}' not found")

    lat, lon = float(location["lat"]), float(location["lon"])
    country_code = location["address"].get("country_code", "").upper()
    flag = country_flag(country_code)
    
    city_name = location.get("name", city)
    country_name = location["address"].get("country", "")
    display_name = location.get("display_name", f"{city_name}, {country_name}")

    weather_data = get_weather_data(lat, lon)
    tz = pytz.timezone(weather_data["timezone"])

    current = weather_data["current"]
    temp = current["temperature_2m"]
    humidity = current["relative_humidity_2m"]
    code = current["weather_code"]
    wind = current.get("wind_speed_10m", 0)

    desc, emoji = weather_description(code)
    recommendations = get_recommendations_for_temp(temp)

    # Prepare 24-hour forecast
    hourly_forecast = []
    for i in range(min(24, len(weather_data["hourly"]["time"]))):
        hour_temp = weather_data["hourly"]["temperature_2m"][i]
        hour_code = weather_data["hourly"]["weathercode"][i]
        hour_desc, hour_emoji = weather_description(hour_code)
        hour_recommendations = get_recommendations_for_temp(hour_temp)
        
        hourly_forecast.append({
            "time": weather_data["hourly"]["time"][i].split("T")[1][:5],
            "temperature": round(hour_temp),
            "humidity": weather_data["hourly"]["relative_humidity_2m"][i],
            "wind": round(weather_data["hourly"]["wind_speed_10m"][i]),
            "weather_code": hour_code,
            "weather_desc": hour_desc,
            "weather_emoji": hour_emoji,
            "feels_like": round(weather_data["hourly"]["apparent_temperature"][i]),
            "recommendations": hour_recommendations
        })
    
    # Prepare 7-day forecast
    daily_forecast = []
    for i in range(len(weather_data["daily"]["time"])):
        max_temp = weather_data["daily"]["temperature_2m_max"][i]
        min_temp = weather_data["daily"]["temperature_2m_min"][i]
        avg_temp = (max_temp + min_temp) / 2
        day_code = weather_data["daily"]["weathercode"][i]
        day_desc, day_emoji = weather_description(day_code)
        day_recommendations = get_recommendations_for_temp(avg_temp)
        
        daily_forecast.append({
            "date": weather_data["daily"]["time"][i],
            "max_temp": round(max_temp),
            "min_temp": round(min_temp),
            "weather_code": day_code,
            "weather_desc": day_desc,
            "weather_emoji": day_emoji,
            "sunrise": weather_data["daily"]["sunrise"][i].split("T")[1][:5],
            "sunset": weather_data["daily"]["sunset"][i].split("T")[1][:5],
            "wind": round(weather_data["daily"]["wind_speed_10m_max"][i]),
            "recommendations": day_recommendations
        })

    response = {
        "success": True,
        "location": {
            "city": city_name,
            "country": country_name,
            "country_flag": flag,
            "display_name": display_name,
            "lat": lat,
            "lon": lon
        },
        "local_time": datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S"),
        "timezone": weather_data["timezone"],
        "current": {
            "temperature": round(temp),
            "feels_like": round(temp),
            "weather": {
                "desc": desc,
                "emoji": emoji,
                "icon": "weather"
            },
            "wind": round(wind),
            "humidity": round(humidity),
            "recommendations": {
                "wear": recommendations["wear"],
                "activities": recommendations["activities"],
                "foods": recommendations["foods"],
                "tips": ["Stay hydrated", "Check weather updates", "Enjoy your day"]
            }
        },
        "hourly": [
            {
                "time": hour["time"],
                "temp": hour["temperature"],
                "weather": {
                    "desc": hour["weather_desc"],
                    "emoji": hour["weather_emoji"]
                },
                "wind": hour["wind"],
                "humidity": hour["humidity"],
                "feels_like": hour["feels_like"],
                "rain_chance": 10,
                "recommendations": {
                    "wear": hour["recommendations"]["wear"][0] if hour["recommendations"]["wear"] else "Comfortable clothes",
                    "activity": hour["recommendations"]["activities"][0] if hour["recommendations"]["activities"] else "Normal activities",
                    "food": hour["recommendations"]["foods"][0] if hour["recommendations"]["foods"] else "Regular meals",
                    "tip": "Enjoy the weather"
                }
            }
            for hour in hourly_forecast
        ],
        "daily": [
            {
                "date": day["date"],
                "min_temp": day["min_temp"],
                "max_temp": day["max_temp"],
                "weather": {
                    "desc": day["weather_desc"],
                    "emoji": day["weather_emoji"]
                },
                "sunrise": day["sunrise"],
                "sunset": day["sunset"],
                "wind": day["wind"],
                "uv_index": 5,
                "precipitation": 0.0,
                "recommendations": {
                    "wear": day["recommendations"]["wear"][:2],
                    "activities": day["recommendations"]["activities"][:2],
                    "foods": day["recommendations"]["foods"][:2],
                    "tips": ["Great day", "Stay active"]
                }
            }
            for day in daily_forecast
        ]
    }
    
    print(f"=== Weather data ready for {city_name} ===")
    return response

# Routes
@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("login.html")
        
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            session["user"] = user.username
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials", "error")
    
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("register.html")
        
        if password != confirm_password:
            flash("Passwords do not match", "error")
            return render_template("register.html")
        
        if User.query.filter_by(username=username).first():
            flash("Username already exists", "error")
            return render_template("register.html")
        
        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))
    
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        flash("Please login to access dashboard", "error")
        return redirect(url_for("login"))
    
    print(f"Dashboard loaded for user: {session['user']}")
    return render_template("dashboard.html", user=session["user"])

@app.route("/get_weather", methods=["POST"])
def get_weather_route():
    print("=== WEATHER REQUEST RECEIVED ===")
    
    if "user" not in session:
        print("ERROR: User not in session")
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    # Accept both JSON and form data
    if request.is_json:
        city = request.json.get("city")
    else:
        city = request.form.get("city")
    
    print(f"City received: '{city}'")
    
    if not city:
        print("ERROR: No city provided")
        return jsonify({"success": False, "error": "City name is required"}), 400
    
    try:
        weather_data = get_weather_for_city(city.strip())
        print(f"SUCCESS: Weather data retrieved for {city}")
        return jsonify(weather_data)
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))

# Initialize database
with app.app_context():
    db.create_all()
    print("Database initialized")

if __name__ == "__main__":
    print("Starting ClimeXpert Weather App...")
    print("Visit: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)