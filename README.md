🌤️ AeroSky - Current Weather Service (Microservice 6)

📖 Description
This microservice allows other programs to:
- Query the current weather for a specific location (retrieving temperature, conditions, humidity, and wind speed).
- Get a 24-hour temperature forecast.
- Manage a history log of searched locations.

The microservice communicates using REST API requests with JSON over HTTP. It also exposes a premium, ultra-fast graphical dashboard UI to view current weather metrics and visualize trends instantly.

---

📡 Communication Contract

📤 Query Weather Data
Other programs can communicate with the Current Weather Service by sending HTTP GET requests to the Flask API.

🔗 Endpoint
GET /weather

📋 Required & Optional Parameters
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `location` | string | **(Required)** The city name or ZIP code to query (e.g., `Seattle`, `London`, `90210`). |
| `units` | string | *(Optional)* The units system: `metric` (Celsius/km/h, default) or `imperial` (Fahrenheit/mph). |

📥 Example Request URL
http://127.0.0.1:5006/weather?location=Seattle&units=metric

💻 Example Python Request
```python
import requests

response = requests.get(
    "http://127.0.0.1:5006/weather",
    params={
        "location": "Seattle",
        "units": "metric"
    }
)

print(response.json())
```

📬 Receiving Data
The microservice returns JSON responses representing the weather details and a 24-hour trend forecast.

📦 Example Response
```json
{
  "query_id": "query_d443bf29",
  "status": "success",
  "location": "Seattle",
  "country": "United States",
  "latitude": 47.6062,
  "longitude": -122.3321,
  "temperature": 15.6,
  "conditions": "Partly Cloudy",
  "emoji": "⛅",
  "humidity": 65,
  "wind_speed": 10.2,
  "units": "metric",
  "timestamp": "2026-06-05T01:30:00.123456",
  "forecast": [
    {
      "time": "2026-06-05T00:00",
      "temperature": 15.0,
      "conditions": "Partly Cloudy",
      "emoji": "⛅"
    },
    {
      "time": "2026-06-05T01:00",
      "temperature": 15.6,
      "conditions": "Partly Cloudy",
      "emoji": "⛅"
    }
  ]
}
```

---

🔒 Get Weather Query History
🔗 Endpoint
GET /weather/history

📦 Example Response
```json
[
  {
    "query_id": "query_d443bf29",
    "location": "Seattle, United States",
    "temperature": 15.6,
    "conditions": "Partly Cloudy",
    "emoji": "⛅",
    "humidity": 65,
    "wind_speed": 10.2,
    "units": "metric",
    "timestamp": "2026-06-05T01:30:00.123456"
  }
]
```

---

🧹 Clear Weather Query History
🔗 Endpoint
DELETE /weather/history

📦 Example Response
```json
{
  "message": "Weather search history cleared successfully."
}
```

---

📊 UML Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant WeatherService as AeroSky Microservice
    participant GeocodingAPI as Open-Meteo Geocoding
    participant WeatherAPI as Open-Meteo Weather

    Client->>WeatherService: GET /weather?location=Seattle&units=metric
    activate WeatherService
    WeatherService->>GeocodingAPI: Query coordinates for "Seattle"
    GeocodingAPI-->>WeatherService: Return latitude & longitude (47.6, -122.3)
    
    WeatherService->>WeatherAPI: Request weather data for (47.6, -122.3)
    WeatherAPI-->>WeatherService: Return current metrics & hourly forecast
    
    Note over WeatherService: Process weather codes, format metrics,<br/>and save query to weather_history.json
    
    WeatherService-->>Client: Return JSON response
    deactivate WeatherService
```

---

▶️ How to Run the Microservice

📦 Install Dependencies
```bash
pip install flask requests
```

🚀 Start the Microservice
```bash
python app.py
```
*Note: The Flask application runs on port `5006`.*

🖥️ Open the Graphical Dashboard
Open your browser and navigate to: http://127.0.0.1:5006

🧪 Run the Test Program
Open a second terminal and run:
```bash
python test_program.py
```

📝 Notes
- 🌐 Communication occurs purely through REST API requests using HTTP and JSON.
- 💾 Weather searches and cached metrics persist in `weather_history.json`.
- ⚡ Under 3-Second Budget: Calls to Geocoding and Weather APIs are optimized and execute in parallel sequence to load under 3 seconds.
