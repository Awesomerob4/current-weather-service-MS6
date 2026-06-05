import requests
import json
import time
import sys

# Reconfigure stdout to support UTF-8 characters (emojis) on Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_URL = "http://127.0.0.1:5006"

def print_separator(title):
    print("\n" + "=" * 60)
    print(f" {title} ")
    print("=" * 60)

def test_weather_queries():
    print_separator("Testing GET /weather (Query Weather)")
    
    locations = [
        {"location": "Seattle", "units": "metric"},
        {"location": "London", "units": "imperial"},
        {"location": "Tokyo", "units": "metric"}
    ]

    for item in locations:
        loc = item["location"]
        units = item["units"]
        print(f"Querying weather for '{loc}' in {units} units...")
        start_time = time.time()
        
        try:
            res = requests.get(f"{BASE_URL}/weather", params={"location": loc, "units": units})
            elapsed = time.time() - start_time
            
            if res.status_code == 200:
                data = res.json()
                print(f"Success! Response time: {elapsed:.2f}s (Budget: 3.0s)")
                # Print key metrics
                print(f"  Location: {data['location']}, {data['country']}")
                print(f"  Temperature: {data['temperature']}°{'C' if units == 'metric' else 'F'}")
                print(f"  Conditions: {data['conditions']} {data['emoji']}")
                print(f"  Humidity: {data['humidity']}%")
                print(f"  Wind Speed: {data['wind_speed']} {'km/h' if units == 'metric' else 'mph'}")
                print(f"  Forecast (first 3 hours):")
                for f in data['forecast'][:3]:
                    # Extract just time HH:MM
                    t_str = f['time'].split('T')[-1]
                    print(f"    - {t_str}: {f['temperature']}° • {f['conditions']} {f['emoji']}")
                
                # Verify performance budget
                if elapsed < 3.0:
                    print("  [PASS] Load time is within the 3-second budget.")
                else:
                    print("  [FAIL] Load time exceeded the 3-second budget!")
            else:
                print(f"Error {res.status_code}: {res.text}")
        except requests.exceptions.ConnectionError:
            print("Connection error: Is app.py running on port 5006?")
            return False
        time.sleep(0.2)
    return True

def test_invalid_location():
    print_separator("Testing GET /weather with Invalid Location")
    loc = "InvalidCity12345XYZ"
    print(f"Querying weather for invalid location '{loc}'...")
    try:
        res = requests.get(f"{BASE_URL}/weather", params={"location": loc})
        print(f"Status Code: {res.status_code} (Expected: 404)")
        print(f"Response: {json.dumps(res.json(), indent=2)}")
        if res.status_code == 404:
            print("  [PASS] Returned 404 for invalid location.")
        else:
            print("  [FAIL] Did not return 404!")
    except Exception as e:
        print(f"Error running test: {e}")

def test_history():
    print_separator("Testing GET /weather/history (Retrieve Logged Searches)")
    try:
        res = requests.get(f"{BASE_URL}/weather/history")
        if res.status_code == 200:
            history = res.json()
            print(f"Retrieved {len(history)} entries in history:")
            print(json.dumps(history, indent=2))
            print("  [PASS] Stored queries retrieved successfully.")
        else:
            print(f"Error {res.status_code}: {res.text}")
    except Exception as e:
        print(f"Error running test: {e}")

def test_clear_history():
    print_separator("Testing DELETE /weather/history (Clear Searches)")
    try:
        res = requests.delete(f"{BASE_URL}/weather/history")
        if res.status_code == 200:
            print(f"Response: {res.json()['message']}")
            # Verify history is now empty
            history_res = requests.get(f"{BASE_URL}/weather/history")
            if len(history_res.json()) == 0:
                print("  [PASS] History is empty after clearing.")
            else:
                print("  [FAIL] History was not cleared!")
        else:
            print(f"Error {res.status_code}: {res.text}")
    except Exception as e:
        print(f"Error running test: {e}")

if __name__ == "__main__":
    print("Starting AeroSky Weather Microservice Test Program...")
    print("Reminder: Make sure app.py is running on port 5006 before launching this script.")
    success = test_weather_queries()
    if success:
        test_invalid_location()
        test_history()
        test_clear_history()
