from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import requests
import math
import os
from collections import deque
import heapq
from backend.auth import hash_password, create_token, token_required, admin_required
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Lấy đường dẫn thư mục hiện tại
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load dữ liệu Berlin U-Bahn
with open(os.path.join(BASE_DIR, "backend/data/stations.json"), encoding='utf-8') as f:
    stations = json.load(f)

with open(os.path.join(BASE_DIR, "backend/data/edges.json"), encoding='utf-8') as f:
    graph = json.load(f)

# Load users
USERS_FILE = os.path.join(BASE_DIR, "backend/data/users.json")

def load_users():
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

# Mapping địa điểm phổ biến sang tên chính xác
POPULAR_PLACES = {
    # Địa danh nổi tiếng
    "brandenburg gate": "Brandenburger Tor",
    "brandenburger tor": "Brandenburger Tor",
    "cổng brandenburg": "Brandenburger Tor",
    "nhà thờ berlin": "Berliner Dom",
    "berlin cathedral": "Berliner Dom",
    "nhà thờ": "Berliner Dom",
    "cathedral": "Berliner Dom",
    "tháp tivi": "Fernsehturm Berlin",
    "tv tower": "Fernsehturm Berlin",
    "checkpoint charlie": "Checkpoint Charlie",
    "reichstag": "Reichstag",
    
    # Ga tàu
    "alexanderplatz": "Alexanderplatz",
    "alex": "Alexanderplatz",
    "potsdamer platz": "Potsdamer Platz",
    "zoo": "Zoologischer Garten",
    "vườn thú": "Zoologischer Garten",
    "hauptbahnhof": "Hauptbahnhof",
    "ga chính": "Hauptbahnhof",
    "main station": "Hauptbahnhof",
    
    # Khu vực / Quận
    "mitte": "Mitte Berlin",
    "kreuzberg": "Kreuzberg Berlin",
    "charlottenburg": "Charlottenburg Berlin",
    "prenzlauer berg": "Prenzlauer Berg Berlin",
    "friedrichshain": "Friedrichshain Berlin",
    "neukölln": "Neukölln Berlin",
    "tempelhof": "Tempelhof Berlin",
    "schöneberg": "Schöneberg Berlin",
    
    # Đường phố nổi tiếng
    "unter den linden": "Unter den Linden, Berlin",
    "kurfürstendamm": "Kurfürstendamm, Berlin",
    "ku'damm": "Kurfürstendamm, Berlin",
    "friedrichstraße": "Friedrichstraße, Berlin",
    "karl-marx-allee": "Karl-Marx-Allee, Berlin",
}


# ========== THUẬT TOÁN TÌM ĐƯỜNG ==========

# 1. BFS (Breadth-First Search)
def bfs(graph, start, goal):
    """
    Thuật toán BFS - tìm đường đi với ít ga nhất
    """
    queue = deque([[start]])
    visited = set()

    while queue:
        path = queue.popleft()
        node = path[-1]

        if node == goal:
            return path

        if node not in visited:
            visited.add(node)
            for n in graph.get(node, []):
                new = list(path)
                new.append(n)
                queue.append(new)

    return []


# 2. Dijkstra
def dijkstra(graph, start, goal):
    """
    Thuật toán Dijkstra - tìm đường đi ngắn nhất theo khoảng cách
    """
    pq = [(0, start, [start])]
    visited = set()

    while pq:
        cost, node, path = heapq.heappop(pq)

        if node == goal:
            return path

        if node in visited:
            continue
            
        visited.add(node)

        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                # Tính khoảng cách thực tế
                dist = haversine(
                    stations[node]["lat"], stations[node]["lon"],
                    stations[neighbor]["lat"], stations[neighbor]["lon"]
                )
                new_cost = cost + dist
                new_path = path + [neighbor]
                heapq.heappush(pq, (new_cost, neighbor, new_path))

    return []


# 3. A* (A-star)
def astar(graph, start, goal):
    """
    Thuật toán A* - tìm đường đi tối ưu với heuristic
    """
    def heuristic(node1, node2):
        """Ước tính khoảng cách từ node1 đến node2"""
        return haversine(
            stations[node1]["lat"], stations[node1]["lon"],
            stations[node2]["lat"], stations[node2]["lon"]
        )
    
    pq = [(0, start, [start])]
    g_score = {start: 0}
    visited = set()

    while pq:
        _, node, path = heapq.heappop(pq)

        if node == goal:
            return path

        if node in visited:
            continue
            
        visited.add(node)

        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                # G-score: khoảng cách thực tế từ start
                dist = haversine(
                    stations[node]["lat"], stations[node]["lon"],
                    stations[neighbor]["lat"], stations[neighbor]["lon"]
                )
                tentative_g = g_score[node] + dist
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    # F-score = G-score + Heuristic
                    f_score = tentative_g + heuristic(neighbor, goal)
                    new_path = path + [neighbor]
                    heapq.heappush(pq, (f_score, neighbor, new_path))

    return []


def haversine(lat1, lon1, lat2, lon2):
    """
    Tính khoảng cách giữa 2 điểm theo công thức Haversine (km)
    """
    R = 6371  # Bán kính Trái Đất (km)

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat/2)**2 +
        math.cos(math.radians(lat1)) *
        math.cos(math.radians(lat2)) *
        math.sin(dlon/2)**2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c


def nearest_station(lat, lon):
    """
    Tìm ga gần nhất với tọa độ cho trước
    Trả về: (tên_ga, khoảng_cách_km)
    """
    best = None
    best_dist = 999999

    for name, data in stations.items():
        d = haversine(lat, lon, data["lat"], data["lon"])

        if d < best_dist:
            best = name
            best_dist = d

    return best, best_dist


def geocode(place):
    """
    Chuyển đổi tên địa điểm thành tọa độ
    Hỗ trợ: ga tàu, địa danh, đường phố, quận, khu vực...
    """
    # Kiểm tra mapping địa điểm phổ biến trước
    place_lower = place.lower().strip()
    if place_lower in POPULAR_PLACES:
        place = POPULAR_PLACES[place_lower]
    
    url = "https://nominatim.openstreetmap.org/search"
    
    # Thử nhiều cách search với mức độ cụ thể khác nhau
    search_queries = [
        # Thử tìm chính xác địa điểm ở Berlin
        {"q": place, "city": "Berlin", "country": "Germany"},
        # Thử với thêm "Berlin" vào query
        {"q": f"{place} Berlin Germany"},
        # Thử tìm đường phố ở Berlin
        {"q": place, "street": place, "city": "Berlin"},
        # Thử tìm quận/khu vực ở Berlin
        {"q": f"{place} district Berlin"},
        # Thử tìm tổng quát
        {"q": f"{place} Berlin"},
        # Cuối cùng thử không có Berlin (trường hợp đã có Berlin trong tên)
        {"q": place},
    ]
    
    for query_params in search_queries:
        params = {
            "format": "json",
            "limit": 5,  # Lấy nhiều kết quả để chọn tốt nhất
            "addressdetails": 1,
            "countrycodes": "de"  # Chỉ tìm ở Đức
        }
        params.update(query_params)

        try:
            r = requests.get(url, params=params, headers={"User-Agent": "berlin-metro-app"}, timeout=5)
            data = r.json()

            if len(data) > 0:
                # Ưu tiên kết quả ở Berlin
                for result in data:
                    address = result.get("address", {})
                    # Kiểm tra xem có phải Berlin không
                    if (address.get("city") == "Berlin" or 
                        address.get("town") == "Berlin" or
                        address.get("state") == "Berlin" or
                        "Berlin" in result.get("display_name", "")):
                        return {
                            "lat": float(result["lat"]),
                            "lon": float(result["lon"]),
                            "display_name": result.get("display_name", place)
                        }
                
                # Nếu không tìm thấy ở Berlin, lấy kết quả đầu tiên
                return {
                    "lat": float(data[0]["lat"]),
                    "lon": float(data[0]["lon"]),
                    "display_name": data[0].get("display_name", place)
                }
        except Exception as e:
            print(f"Geocoding error with params {query_params}: {e}")
            continue
    
    # Nếu không tìm thấy bằng geocoding, thử tìm trong danh sách ga
    for station_name in stations.keys():
        if place_lower in station_name.lower() or station_name.lower() in place_lower:
            return {
                "lat": stations[station_name]["lat"],
                "lon": stations[station_name]["lon"],
                "display_name": f"{station_name} (U-Bahn Station)"
            }
    
    return None


def calculate_route_distance(path):
    """
    Tính tổng khoảng cách của tuyến đường metro
    """
    total_distance = 0
    for i in range(len(path) - 1):
        s1 = path[i]
        s2 = path[i + 1]
        
        if s1 in stations and s2 in stations:
            dist = haversine(
                stations[s1]["lat"], stations[s1]["lon"],
                stations[s2]["lat"], stations[s2]["lon"]
            )
            total_distance += dist
    
    return total_distance


@app.route("/route_place")
def route_place():
    """
    API tìm đường đi giữa 2 địa điểm bằng 3 thuật toán
    """
    start_place = request.args.get("start")
    end_place = request.args.get("end")

    if not start_place or not end_place:
        return jsonify({"error": "Vui lòng nhập điểm bắt đầu và điểm đến"})

    # Geocode địa điểm
    start_geo = geocode(start_place)
    end_geo = geocode(end_place)

    if not start_geo or not end_geo:
        return jsonify({"error": "Không tìm thấy địa điểm. Vui lòng thử lại với tên cụ thể hơn (VD: Friedrichstraße Berlin, Mitte district...)"})

    # Tìm ga gần nhất
    start_station, start_walk_dist = nearest_station(start_geo["lat"], start_geo["lon"])
    end_station, end_walk_dist = nearest_station(end_geo["lat"], end_geo["lon"])

    # Tìm đường đi bằng 3 thuật toán
    algorithms = [
        {"name": "BFS", "func": bfs, "color": "#0066cc", "description": "Ít ga nhất"},
        {"name": "Dijkstra", "func": dijkstra, "color": "#00aa44", "description": "Quãng đường ngắn nhất"},
        {"name": "A*", "func": astar, "color": "#ff6600", "description": "Tối ưu với heuristic"}
    ]
    
    all_routes = []
    unique_routes = []
    seen_paths = set()
    
    for algo in algorithms:
        path = algo["func"](graph, start_station, end_station)
        
        if not path:
            continue
        
        # Tạo signature của path để check trùng
        path_signature = tuple(path)
        
        # Tạo tọa độ cho đường đi
        coords = [[stations[p]["lat"], stations[p]["lon"]] for p in path]
        
        # Tính khoảng cách
        metro_distance = calculate_route_distance(path)
        total_walk_distance = start_walk_dist + end_walk_dist
        
        # Tính thời gian
        metro_time = (len(path) - 1) * 2
        walk_time = round(total_walk_distance * 12)
        total_time = metro_time + walk_time
        
        route_data = {
            "algorithm": algo["name"],
            "color": algo["color"],
            "description": algo["description"],
            "path": path,
            "coords": coords,
            "metro_distance": round(metro_distance, 2),
            "walk_distance": round(total_walk_distance, 2),
            "num_stations": len(path),
            "total_time": total_time,
            "metro_time": metro_time,
            "walk_time": walk_time,
            "algorithms_used": [algo["name"]]  # Track which algorithms found this route
        }
        
        all_routes.append(route_data)
        
        # Chỉ thêm vào unique_routes nếu path chưa thấy
        if path_signature not in seen_paths:
            seen_paths.add(path_signature)
            unique_routes.append(route_data)
        else:
            # Nếu path đã tồn tại, thêm tên thuật toán vào route đó
            for route in unique_routes:
                if tuple(route["path"]) == path_signature:
                    route["algorithms_used"].append(algo["name"])
                    break

    if not unique_routes:
        return jsonify({"error": "Không tìm thấy đường đi"})

    # Cập nhật mô tả cho các route dựa trên algorithms_used
    for route in unique_routes:
        if len(route["algorithms_used"]) > 1:
            route["description"] = f"Tối ưu ({', '.join(route['algorithms_used'])})"
        # Nếu chỉ có 1 thuật toán, giữ nguyên description gốc

    return jsonify({
        "start_place": start_geo.get("display_name", start_place),
        "end_place": end_geo.get("display_name", end_place),
        "start_station": start_station,
        "end_station": end_station,
        "start_walk_dist": round(start_walk_dist, 2),
        "end_walk_dist": round(end_walk_dist, 2),
        "routes": unique_routes,
        "total_algorithms": len(algorithms),
        "unique_routes_count": len(unique_routes)
    })


@app.route("/stations")
def get_stations():
    """
    API lấy danh sách tất cả các ga
    """
    return jsonify({
        "total": len(stations),
        "stations": list(stations.keys())
    })


@app.route("/suggestions")
def get_suggestions():
    """
    API gợi ý địa điểm phổ biến
    """
    popular = [
        "Alexanderplatz",
        "Brandenburg Gate",
        "Brandenburger Tor",
        "Potsdamer Platz",
        "Checkpoint Charlie",
        "Hauptbahnhof",
        "Zoologischer Garten",
        "Berliner Dom",
        "Reichstag",
        "Friedrichstraße",
        "Kurfürstendamm",
        "Warschauer Straße",
    ]
    
    # Thêm một số ga phổ biến
    popular_stations = [
        "Alexanderplatz",
        "Potsdamer Platz", 
        "Friedrichstraße",
        "Hauptbahnhof",
        "Zoologischer Garten",
        "Nollendorfplatz",
        "Wittenbergplatz",
    ]
    
    return jsonify({
        "popular_places": popular,
        "popular_stations": popular_stations
    })


# ============================================
# AUTHENTICATION APIs
# ============================================

@app.route("/register", methods=["POST"])
def register():
    """Đăng ký user mới"""
    data = request.get_json()
    
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    email = data.get("email", "").strip()
    
    if not username or not password:
        return jsonify({"error": "Username và password không được để trống"}), 400
    
    if len(password) < 6:
        return jsonify({"error": "Password phải có ít nhất 6 ký tự"}), 400
    
    users = load_users()
    
    # Kiểm tra username đã tồn tại
    for user in users.values():
        if user["username"].lower() == username.lower():
            return jsonify({"error": "Username đã tồn tại"}), 400
    
    # Tạo user mới
    new_id = str(max([int(uid) for uid in users.keys()]) + 1)
    users[new_id] = {
        "id": new_id,
        "username": username,
        "password": hash_password(password),
        "role": "user",  # Mặc định là user
        "email": email,
        "created_at": datetime.utcnow().isoformat()
    }
    
    save_users(users)
    
    return jsonify({
        "message": "Đăng ký thành công!",
        "user": {
            "id": new_id,
            "username": username,
            "role": "user"
        }
    }), 201


@app.route("/login", methods=["POST"])
def login():
    """Đăng nhập"""
    data = request.get_json()
    
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    
    if not username or not password:
        return jsonify({"error": "Username và password không được để trống"}), 400
    
    users = load_users()
    
    # Tìm user
    user_found = None
    for user in users.values():
        if user["username"].lower() == username.lower():
            user_found = user
            break
    
    if not user_found:
        return jsonify({"error": "Username hoặc password không đúng"}), 401
    
    # Verify password
    if hash_password(password) != user_found["password"]:
        return jsonify({"error": "Username hoặc password không đúng"}), 401
    
    # Tạo token
    token = create_token(
        user_id=user_found["id"],
        username=user_found["username"],
        role=user_found["role"]
    )
    
    return jsonify({
        "message": "Đăng nhập thành công!",
        "token": token,
        "user": {
            "id": user_found["id"],
            "username": user_found["username"],
            "role": user_found["role"],
            "email": user_found.get("email", "")
        }
    })


@app.route("/me", methods=["GET"])
@token_required
def get_current_user():
    """Lấy thông tin user hiện tại (cần token)"""
    return jsonify({
        "user": {
            "id": request.user["user_id"],
            "username": request.user["username"],
            "role": request.user["role"]
        }
    })


@app.route("/admin/users", methods=["GET"])
@admin_required
def get_all_users():
    """Lấy danh sách tất cả users (chỉ admin)"""
    users = load_users()
    
    users_list = []
    for user in users.values():
        users_list.append({
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "email": user.get("email", ""),
            "created_at": user.get("created_at", "")
        })
    
    return jsonify({"users": users_list})


@app.route("/admin/users/<user_id>", methods=["DELETE"])
@admin_required
def delete_user(user_id):
    """Xóa user (chỉ admin)"""
    users = load_users()
    
    if user_id not in users:
        return jsonify({"error": "User không tồn tại"}), 404
    
    # Không cho xóa chính mình
    if user_id == request.user["user_id"]:
        return jsonify({"error": "Không thể xóa chính mình"}), 400
    
    deleted_username = users[user_id]["username"]
    del users[user_id]
    save_users(users)
    
    return jsonify({
        "message": f"Đã xóa user {deleted_username}"
    })


if __name__ == "__main__":
    print("=" * 60)
    print("🚇 Berlin U-Bahn Route Finder API")
    print("=" * 60)
    print(f"📍 Loaded {len(stations)} stations")
    print(f"🔗 Loaded {len(graph)} connections")
    print(f"🚀 Server running at http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)
