import os
import json
import uuid
import datetime
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

DB_FILE = os.path.join(os.path.dirname(__file__), 'weather_history.json')

# WMO Weather interpretation codes (WW) to condition text and emoji
WMO_CODES = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing Rime Fog", "🌫️"),
    51: ("Light Drizzle", "🌧️"),
    53: ("Moderate Drizzle", "🌧️"),
    55: ("Dense Drizzle", "🌧️"),
    56: ("Light Freezing Drizzle", "🌧️❄️"),
    57: ("Dense Freezing Drizzle", "🌧️❄️"),
    61: ("Slight Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),
    66: ("Light Freezing Rain", "🌧️❄️"),
    67: ("Heavy Freezing Rain", "🌧️❄️"),
    71: ("Slight Snowfall", "🌨️"),
    73: ("Moderate Snowfall", "🌨️"),
    75: ("Heavy Snowfall", "🌨️"),
    77: ("Snow Grains", "🌨️"),
    80: ("Slight Rain Showers", "🌦️"),
    81: ("Moderate Rain Showers", "🌦️"),
    82: ("Violent Rain Showers", "🌦️"),
    85: ("Slight Snow Showers", "🌨️"),
    86: ("Heavy Snow Showers", "🌨️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with Hail", "⛈️🌨️"),
    99: ("Thunderstorm with Heavy Hail", "⛈️🌨️")
}

def get_condition(code):
    return WMO_CODES.get(code, ("Unknown", "❓"))

def load_history():
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return []

def save_history(history):
    try:
        with open(DB_FILE, 'w') as f:
            json.dump(history, f, indent=2)
        return True
    except Exception:
        return False

# REST API Endpoint: Query Weather
@app.route('/weather', methods=['GET'])
def get_weather():
    location = request.args.get('location')
    units = request.args.get('units', 'metric').lower()

    if not location:
        return jsonify({"error": "Missing parameter: location"}), 400

    if units not in ['metric', 'imperial']:
        return jsonify({"error": "units parameter must be either 'metric' or 'imperial'"}), 400

    # 1. Geocoding API: Find latitude and longitude for the location
    geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}&count=1&language=en&format=json"
    try:
        geo_response = requests.get(geocode_url, timeout=5)
        geo_response.raise_for_status()
        geo_data = geo_response.json()
    except Exception as e:
        return jsonify({"error": f"Failed to contact Geocoding service: {str(e)}"}), 502

    results = geo_data.get('results')
    if not results or len(results) == 0:
        return jsonify({"error": f"Location '{location}' not found."}), 404

    target = results[0]
    lat = target.get('latitude')
    lon = target.get('longitude')
    name = target.get('name')
    country = target.get('country', '')
    timezone = target.get('timezone', 'auto')

    # 2. Weather Forecast API: Get current weather and hourly forecast
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&hourly=temperature_2m,weather_code&timezone={timezone}"
    
    if units == 'imperial':
        weather_url += "&temperature_unit=fahrenheit&wind_speed_unit=mph"

    try:
        weather_response = requests.get(weather_url, timeout=5)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
    except Exception as e:
        return jsonify({"error": f"Failed to contact Weather service: {str(e)}"}), 502

    current = weather_data.get('current')
    if not current:
        return jsonify({"error": "Failed to parse weather details."}), 500

    temp = current.get('temperature_2m')
    humidity = current.get('relative_humidity_2m')
    wind_speed = current.get('wind_speed_10m')
    weather_code = current.get('weather_code')
    
    cond_text, emoji = get_condition(weather_code)

    timestamp = datetime.datetime.now().isoformat()
    query_id = f"query_{uuid.uuid4().hex[:8]}"

    # Parse forecast (next 24 hours of hourly data)
    hourly = weather_data.get('hourly', {})
    hourly_times = hourly.get('time', [])
    hourly_temps = hourly.get('temperature_2m', [])
    hourly_codes = hourly.get('weather_code', [])
    
    forecast_list = []
    # Take up to 24 hours
    for i in range(min(24, len(hourly_times))):
        c_text, c_emoji = get_condition(hourly_codes[i])
        forecast_list.append({
            "time": hourly_times[i],
            "temperature": hourly_temps[i],
            "conditions": c_text,
            "emoji": c_emoji
        })

    # Prepare response object
    weather_result = {
        "query_id": query_id,
        "status": "success",
        "location": name,
        "country": country,
        "latitude": lat,
        "longitude": lon,
        "temperature": temp,
        "conditions": cond_text,
        "emoji": emoji,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "units": units,
        "timestamp": timestamp,
        "forecast": forecast_list
    }

    # Save to search history
    history = load_history()
    
    # Store simplified version in history to keep database clean (no large forecast array per history entry)
    history_entry = {
        "query_id": query_id,
        "location": f"{name}, {country}" if country else name,
        "temperature": temp,
        "conditions": cond_text,
        "emoji": emoji,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "units": units,
        "timestamp": timestamp
    }
    history.append(history_entry)
    save_history(history)

    return jsonify(weather_result), 200

# REST API Endpoint: Get Weather Query History
@app.route('/weather/history', methods=['GET'])
def get_weather_history():
    history = load_history()
    # Sort history by timestamp descending (newest search first)
    history.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return jsonify(history), 200

# REST API Endpoint: Clear Weather Query History
@app.route('/weather/history', methods=['DELETE'])
def clear_weather_history():
    if save_history([]):
        return jsonify({"message": "Weather search history cleared successfully."}), 200
    else:
        return jsonify({"error": "Failed to clear weather history."}), 500

# Web UI Dashboard
@app.route('/')
def home():
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True, port=5006)
