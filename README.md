# 🚗 Smart Road Intelligence System

### Real-Time Pothole Detection • Risk Modeling • Intelligent Route Navigation

---

## 🧠 What is this?

A **real-time road intelligence system** that detects potholes, analyzes environmental risk, and intelligently guides vehicles through safer routes.

This project goes beyond detection — it models the **entire lifecycle of road damage** and enables **data-driven navigation decisions**.

---

## ⚡ Why this matters

Bad roads are not just inconvenient — they are:

* 🚑 Safety hazards
* 🚗 Vehicle damage risks
* 🏙️ Urban infrastructure challenges

This system acts as a **digital layer over physical roads**, making them *observable, analyzable, and optimizable*.

---

## 🚀 Core Capabilities

### 🔴 1. Real-Time Pothole Detection

* Simulated vehicle sensors detect road anomalies
* Vibration-based classification of potholes

---

### 🧠 2. Risk Intelligence Engine

Each pothole is enriched with contextual data:

* 🌧️ Rain intensity
* 🛣️ Road type & surface
* ⛰️ Slope
* 🚗 Traffic conditions

👉 Generates a **risk score + severity level**

---

### 🟡 3. Predictive Zones

* Identifies **high-risk regions**
* Detects patterns of road degradation
* Highlights zones likely to worsen

---

### 🛣️ 4. Multi-Route Decision System

* Fetches multiple routes using OSRM
* Computes risk for each route
* Selects the **safest path**, not just shortest

---

### 🧭 5. Intelligent Navigation Modes

**Collection Mode**

* Explore full route
* Detect potholes
* Build dataset

**Navigation Mode**

* Avoid known potholes
* Optimize for safety

---

### 👥 6. Crowdsourced Road Intelligence

* ➕ Users can report potholes
* 🔧 Mark roads as repaired
* 📍 Use current location

👉 Enables **human-in-the-loop validation**

---

### 🔁 7. Pothole Lifecycle Tracking (Advanced)

* Repair events inherit pothole data
* Maintains **historical continuity**
* Enables future analytics like:

  * repair frequency
  * degradation patterns

---

## 🏗️ System Architecture

```text id="sys001"
🚗 Sensor Simulator
        │
        ▼
📡 Flask Backend (API + Storage)
        │
        ▼
🧠 Risk Engine (Context + Scoring)
        │
        ▼
🌐 Interactive Map (Leaflet)
        │
        ▼
🧭 Route Optimization Layer
```

---

## 📸 Live Demo

### 🌍 System Overview

![Overview](assets/overview.png)

### 🛣️ Route Intelligence

![Route](assets/route.png)

### ⚠️ Pothole Detection & Risk Info

![Pothole](assets/pothole.png)

### 🔧 Repair Lifecycle Tracking

![Repair](assets/repair.png)

---

## 🧪 How It Works

1. Vehicle simulator generates movement + vibration
2. Backend classifies potholes
3. Risk engine enriches data
4. Map visualizes:

   * potholes 🔴
   * repairs 🟢
   * prediction zones 🟡
5. Navigation mode selects safest route

---

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Frontend:** HTML, JavaScript, Leaflet
* **Routing:** OSRM (Open Source Routing Machine)
* **Data:** JSON
* **Simulation:** Custom vehicle sensor model

---

## ▶️ Run Locally

```bash id="run001"
# Start server
python src/server.py

# Open map
http://127.0.0.1:5000/map

# Run simulator
python src/sensor_simulator.py
```

Choose mode:

```text id="run002"
1 → Collect data  
2 → Navigate safely  
```

---

## 📊 What makes this different?

Most projects:

> Detect potholes

This project:

> Detects → Analyzes → Predicts → Adapts → Improves

---

## 🧠 AI Usage

AI was used as a development assistant for prototyping and debugging.
System design and integration were implemented independently.

---

## 🚀 Future Scope

* 🤖 ML-based pothole prediction
* 🧭 Advanced graph-based routing
* 📡 Real sensor integration (IoT)
* 🌍 City-scale deployment

---

## 🎯 Applications

* Smart cities
* Driver assistance systems
* Road maintenance planning
* Autonomous navigation systems

---

## 👨‍💻 Author

Gautam Gowda

---

