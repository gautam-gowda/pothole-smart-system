# =========================================
# 🚀 POTHOLE RISK MODEL
# =========================================

import requests
import osmnx as ox

OPENWEATHER_API_KEY = "YOUR_API_KEY_HERE"


# 🌧️ RAIN
def get_rain_history(lat, lon):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={"0d854aa0f5ea77515952587c8390c4c3"}"
        data = requests.get(url, timeout=8).json()

        if data.get("cod") != 200:
            return 0, 0

        rain_now = data.get("rain", {}).get("1h", 0)
        weather_main = data.get("weather", [{}])[0].get("main", "").lower()

        rain_3h = rain_now * 2 if rain_now > 0 else 0
        rain_24h = rain_now * 5 if rain_now > 0 else 0

        if rain_now == 0 and "rain" in weather_main:
            rain_3h = 3
            rain_24h = 10

        return rain_3h, rain_24h

    except:
        return 0, 0


# 🛣️ ROAD
def get_road_features(lat, lon):
    try:
        G = ox.graph_from_point((lat, lon), dist=200, network_type='drive')
        edges = ox.graph_to_gdfs(G, nodes=False)

        hw = edges.iloc[0].get("highway", "residential")
        if isinstance(hw, list):
            hw = hw[0]

        surface = edges.iloc[0].get("surface", "unknown")

        if any(x in hw for x in ["motorway", "primary"]):
            road = "highway"
        elif any(x in hw for x in ["residential", "secondary", "tertiary"]):
            road = "urban"
        else:
            road = "rural"

        return road, surface

    except:
        return "urban", "unknown"


def get_surface_score(surface, road):
    if surface in ["gravel", "dirt", "unpaved"]:
        return 2
    if surface == "unknown":
        return 1 if road == "rural" else 0
    return 0


# ⛰️ SLOPE
def get_slope(lat, lon):
    try:
        url1 = f"https://api.open-elevation.com/api/v1/lookup?locations={lat},{lon}"
        url2 = f"https://api.open-elevation.com/api/v1/lookup?locations={lat+0.002},{lon}"

        e1 = requests.get(url1).json()["results"][0]["elevation"]
        e2 = requests.get(url2).json()["results"][0]["elevation"]

        return abs(e2 - e1)

    except:
        return 1


def get_slope_score(slope):
    if slope > 4:
        return 2
    elif slope > 1:
        return 1
    return 1


# 🚗 TRAFFIC
def get_traffic_score(speed):
    if speed > 60:
        return 2
    elif speed > 30:
        return 1
    return 0


# 🧠 MAIN FUNCTION (IMPORTANT)
def compute_risk(lat, lon, speed=40):

    rain_3h, rain_24h = get_rain_history(lat, lon)
    road, surface = get_road_features(lat, lon)
    slope_val = get_slope(lat, lon)

    rain_score = 0
    if rain_3h > 5:
        rain_score += 3
    elif rain_3h > 2:
        rain_score += 2
    elif rain_3h > 0:
        rain_score += 1

    if rain_24h > 15:
        rain_score += 2

    road_score = 2 if road == "rural" else 1
    surface_score = get_surface_score(surface, road)
    slope_score = get_slope_score(slope_val)
    traffic_score = get_traffic_score(speed)

    score = (
        3 * rain_score +
        2 * road_score +
        2 * surface_score +
        2 * slope_score +
        2 * traffic_score
    )

    return min(score, 10), {
        "rain_3h": rain_3h,
        "rain_24h": rain_24h,
        "road": road,
        "surface": surface,
        "slope": round(slope_val, 2),
        "traffic": traffic_score
    }