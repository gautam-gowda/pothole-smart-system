from flask import Flask, request, jsonify
import json, os, time
from risk_engine import compute_risk

app = Flask(__name__)

# ================= PATH =================
DB_FILE = r"C:\Users\gauta\OneDrive\Desktop\pothole-smart-system\data\events.json"


# ================= DB =================
def load_db():
    if os.path.exists(DB_FILE):
        try:
            return json.load(open(DB_FILE))
        except:
            return []
    return []

def save_db(data):
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    json.dump(data, open(DB_FILE, "w"), indent=4)


# ================= VALIDATE =================
def validate(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
        if not (12.80 <= lat <= 13.20 and 77.40 <= lon <= 77.80):
            return False, None
        return True, (lat, lon)
    except:
        return False, None


# ================= SENSOR =================
@app.route("/update", methods=["POST"])
def update():
    d = request.json
    ok, res = validate(d["lat"], d["lon"])
    if not ok:
        return {"error": "invalid"}, 400

    lat, lon = res
    vib = d.get("vibration", 0)

    t = "pothole" if vib > 2 else "normal"

    if t == "pothole":
        risk, feat = compute_risk(lat, lon, speed=d.get("speed", 40))
        depth = round(risk * 1.2, 2)
    else:
        risk, feat, depth = None, {}, None

    db = load_db()
    db.append({
        "lat": lat,
        "lon": lon,
        "type": t,
        "risk": risk,
        "depth": depth,
        "features": feat,
        "timestamp": time.time(),
        "route": d.get("route", None)
    })
    save_db(db)

    return {"ok": True}


# ================= USER =================
@app.route("/pothole", methods=["POST"])
def pothole():
    d = request.json
    ok, res = validate(d["lat"], d["lon"])
    if not ok:
        return {}, 400

    lat, lon = res
    risk, feat = compute_risk(lat, lon, 40)

    db = load_db()
    db.append({
        "lat": lat,
        "lon": lon,
        "type": "pothole",
        "risk": risk,
        "depth": round(risk * 1.2, 2),
        "features": feat,
        "timestamp": time.time()
    })
    save_db(db)

    return {"ok": True}


# ================= 🔥 REPAIR (UPDATED) =================
@app.route("/repair", methods=["POST"])
def repair():
    d = request.json
    ok, res = validate(d["lat"], d["lon"])
    if not ok:
        return {}, 400

    lat, lon = res

    db = load_db()

    # 🔥 find nearest pothole and inherit data
    matched = None
    for e in reversed(db):  # search latest first
        if e.get("type") == "pothole":
            dist = ((e["lat"] - lat)**2 + (e["lon"] - lon)**2)**0.5
            if dist < 0.0002:
                matched = e
                break

    repair_event = {
        "lat": lat,
        "lon": lon,
        "type": "repair",
        "timestamp": time.time()
    }

    # 🔥 inherit data if found
    if matched:
        repair_event["depth"] = matched.get("depth")
        repair_event["risk"] = matched.get("risk")
        repair_event["features"] = matched.get("features")

    db.append(repair_event)
    save_db(db)

    return {"ok": True}


@app.route("/events")
def events():
    return jsonify(load_db())


# ================= MAP =================
@app.route("/map")
def map_view():
    return """
<!DOCTYPE html>
<html>
<head>
<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>

<style>
body{margin:0;font-family:Arial}
#map{height:85vh}
.bar{padding:10px;background:#eee}
.stats{padding:10px;background:#fafafa;border-top:1px solid #ddd}
button{margin-left:5px}
</style>
</head>

<body>

<div class="bar">
<input id="lat" placeholder="lat">
<input id="lon" placeholder="lon">
<button onclick="addP()">➕</button>
<button onclick="addR()">🔧</button>
<button onclick="loc()">📍</button>
</div>

<div id="map"></div>

<div class="stats">
<b>📊 Analytics</b><br>
Total: <span id="total">0</span> |
Potholes: <span id="potholes">0</span> |
Repairs: <span id="repairs">0</span> |
High Risk: <span id="high">0</span>
</div>

<script>
var map=L.map('map').setView([12.97,77.59],14);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

let markers=[],car=null,lastPopup=null;

function riskInfo(r){
 if(!r) return ["Unknown","gray","No data"];
 if(r<3) return ["LOW","green","Safe road"];
 if(r<6) return ["MEDIUM","orange","Drive carefully"];
 if(r<8) return ["HIGH","orangered","Slow down"];
 return ["VERY HIGH","red","Avoid route"];
}

function dist(a,b){
 let dx=a[0]-b[0];
 let dy=a[1]-b[1];
 return Math.sqrt(dx*dx+dy*dy)*111000;
}

// 🔥 REPAIR BUTTON FUNCTION
function repairHere(lat, lon){
 fetch('/repair',{
   method:'POST',
   headers:{'Content-Type':'application/json'},
   body:JSON.stringify({lat:lat, lon:lon})
 }).then(load);
}

function load(){

 fetch('/events').then(r=>r.json()).then(data=>{

  markers.forEach(m=>map.removeLayer(m));
  markers=[];

  if(!data.length) return;

  let total=data.length, potholes=0, repairs=0, high=0;

  data.forEach(e=>{
    if(e.type==="pothole") potholes++;
    if(e.type==="repair") repairs++;
    if(e.risk && e.risk>=7) high++;
  });

  document.getElementById("total").innerText=total;
  document.getElementById("potholes").innerText=potholes;
  document.getElementById("repairs").innerText=repairs;
  document.getElementById("high").innerText=high;

  data.forEach(e=>{

    if(e.type==="normal") return;

    let [label,color,advice]=riskInfo(e.risk);

    let popup =
      "<b>"+e.type.toUpperCase()+"</b><br>" +
      "<b style='color:"+color+"'>"+label+"</b><br>" +
      "Depth: "+(e.depth||"N/A")+" cm<br>" +
      "Rain: "+(e.features?.rain_3h || "N/A")+"<br>" +
      "Road: "+(e.features?.road || "N/A")+"<br>" +
      "Slope: "+(e.features?.slope || "N/A")+"<br>" +
      "Traffic: "+(e.features?.traffic || "N/A")+"<br><br>" +
      "<b>"+advice+"</b>";

    // 🔥 ADD REPAIR BUTTON ONLY FOR POTHOLE
    if(e.type==="pothole"){
        popup += "<br><button onclick='repairHere("+e.lat+","+e.lon+")'>🔧 Repair</button>";
    }

    let m=L.circleMarker([e.lat,e.lon],{
      color: e.type==="pothole"?"red":"green",
      radius:7
    }).addTo(map);

    m.bindPopup(popup);

    m.on('click', function(){
        lastPopup = m;
        m.openPopup();
        setTimeout(()=>{ m.closePopup(); },40000);
    });

    markers.push(m);
  });

 });
}

function addP(){
 fetch('/pothole',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({lat:lat.value,lon:lon.value})}).then(load);
}

function addR(){
 fetch('/repair',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({lat:lat.value,lon:lon.value})}).then(load);
}

function loc(){
 navigator.geolocation.getCurrentPosition(p=>{
  lat.value=p.coords.latitude;
  lon.value=p.coords.longitude;
  map.setView([lat.value,lon.value],16);
 });
}

map.on('click',e=>{
 lat.value=e.latlng.lat;
 lon.value=e.latlng.lng;
});

setInterval(load,5000);
</script>

</body>
</html>
"""


# ================= START =================
if __name__ == "__main__":
    print("🚀 Server running on http://127.0.0.1:5000")
    app.run(debug=True)