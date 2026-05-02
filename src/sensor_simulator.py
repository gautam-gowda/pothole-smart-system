import time
import random
import math
import requests

SERVER = "http://127.0.0.1:5000"


class VehicleSimulator:
    def __init__(self, start, end):
        self.lat, self.lon = start
        self.dest_lat, self.dest_lon = end
        self.speed = random.uniform(20, 60)
        self.route = []

    # =========================
    # 🛣️ GET MULTIPLE ROUTES
    # =========================
    def get_routes(self):
        try:
            url = f"http://router.project-osrm.org/route/v1/driving/{self.lon},{self.lat};{self.dest_lon},{self.dest_lat}?alternatives=true&overview=full&geometries=geojson"

            res = requests.get(url, timeout=5).json()

            routes = []

            for r in res.get("routes", []):
                coords = r["geometry"]["coordinates"]
                route = [(lat, lon) for lon, lat in coords]
                routes.append(route)

            return routes

        except:
            print("⚠️ Route fetch failed")
            return []

    # =========================
    # 📡 FETCH POTHOLES
    # =========================
    def get_potholes(self):
        try:
            return requests.get(f"{SERVER}/events", timeout=3).json()
        except:
            return []

    # =========================
    # 🧠 ROUTE RISK CALCULATION
    # =========================
    def route_risk(self, route):
        potholes = self.get_potholes()
        risk = 0

        for lat, lon in route:
            for p in potholes:
                if p.get("type") == "pothole":
                    d = ((lat - p["lat"])**2 + (lon - p["lon"])**2)**0.5

                    if d < 0.0002:  # ~20 meters
                        risk += p.get("risk", 5)

        return risk

    # =========================
    # 🧭 CHOOSE BEST ROUTE
    # =========================
    def choose_best_route(self, routes):
        best_route = None
        best_score = float("inf")

        for i, r in enumerate(routes):
            score = self.route_risk(r)
            print(f"Route {i+1} risk score: {score}")

            if score < best_score:
                best_score = score
                best_route = r

        print(f"✅ Selected route with risk: {best_score}")
        return best_route

    # =========================
    # VIBRATION (DETECTION)
    # =========================
    def vibration(self):
        base = random.uniform(0.1, 0.4)

        if random.random() < 0.15:
            return base + random.uniform(2.5, 5)

        return base

    # =========================
    # SEND DATA
    # =========================
    def send(self, vib):
        event = {
            "lat": self.lat,
            "lon": self.lon,
            "speed": self.speed,
            "vibration": vib,
            "type": "pothole" if vib > 2 else "normal",
            "route": self.route
        }

        try:
            requests.post(f"{SERVER}/update", json=event)
        except:
            print("⚠️ Server not running")

    # =========================
    # MAIN RUN
    # =========================
    def run(self):

        # 🔥 MODE SELECTION
        print("\nSelect Mode:")
        print("1. Collect (detect potholes)")
        print("2. Navigate (avoid potholes)")

        choice = input("Enter choice (1/2): ").strip()

        if choice == "1":
            mode = "collect"
        elif choice == "2":
            mode = "navigate"
        else:
            print("Invalid choice, defaulting to collect")
            mode = "collect"

        print("\n🚗 Enter Source")
        self.lat = float(input("Lat: "))
        self.lon = float(input("Lon: "))

        print("🎯 Enter Destination")
        self.dest_lat = float(input("Lat: "))
        self.dest_lon = float(input("Lon: "))

        routes = self.get_routes()

        if not routes:
            print("⚠️ No routes found")
            return

        # =========================
        # MODE BEHAVIOR
        # =========================
        if mode == "navigate":
            print("🧭 Comparing multiple routes...")
            self.route = self.choose_best_route(routes)
        else:
            print("🧪 Collection Mode (shortest route)")
            self.route = routes[0]

        print("\n🚀 Driving...\n")

        for lat, lon in self.route:
            self.lat, self.lon = lat, lon
            vib = self.vibration()

            if mode == "collect" and vib > 2:
                print(f"🚨 Pothole at ({lat:.5f}, {lon:.5f})")
            else:
                print(f"🚗 Moving ({lat:.5f}, {lon:.5f})")

            self.send(vib)
            time.sleep(0.4)

        print("\n🏁 Reached destination!")


if __name__ == "__main__":
    VehicleSimulator((0, 0), (0, 0)).run()