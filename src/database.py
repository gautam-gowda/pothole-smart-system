# =========================================
# 📦 DATABASE SYSTEM (EVENT STORAGE)
# =========================================

import json
import os
import time

DB_FILE = "events.json"


# ================================
# 📂 LOAD DATABASE
# ================================
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return []


# ================================
# 💾 SAVE DATABASE
# ================================
def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ================================
# ➕ ADD EVENT
# ================================
def add_event(lat, lon, event_type):
    db = load_db()

    event = {
        "lat": lat,
        "lon": lon,
        "type": event_type,   # "pothole" or "repair"
        "timestamp": time.time()
    }

    db.append(event)
    save_db(db)

    print("✅ Event added:", event)


# ================================
# 📊 GET ALL EVENTS
# ================================
def get_events():
    return load_db()


# ================================
# 🧠 TEST MODE
# ================================
if __name__ == "__main__":

    print("\n1 → Add pothole")
    print("2 → Add repair")

    choice = input("Select: ")

    lat = float(input("Latitude: "))
    lon = float(input("Longitude: "))

    if choice == "1":
        add_event(lat, lon, "pothole")
    elif choice == "2":
        add_event(lat, lon, "repair")

    print("\n📊 Current DB:")
    print(get_events())