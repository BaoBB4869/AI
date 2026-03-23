# 🚇 Berlin U-Bahn Route Finder

Ứng dụng tìm đường trên hệ thống tàu điện ngầm Berlin U-Bahn với **176 ga tàu thực tế** và **9 tuyến U-Bahn** (U1-U9).

![Berlin U-Bahn](https://img.shields.io/badge/Berlin-U--Bahn-0066cc)
![Stations](https://img.shields.io/badge/Stations-176-green)
![Lines](https://img.shields.io/badge/Lines-9-blue)

## ✨ Tính năng

### 🗺️ **Dữ liệu thực tế**
- 176 ga tàu điện ngầm Berlin với tọa độ GPS chính xác
- 9 tuyến U-Bahn: U1, U2, U3, U4, U5, U6, U7, U8, U9
- Kết nối thực tế giữa các ga theo sơ đồ Berlin U-Bahn

### 📊 **Thông tin chi tiết**
- ✅ **Khoảng cách Metro** (km): Tổng quãng đường đi tàu
- ✅ **Khoảng cách đi bộ** (km): Từ điểm xuất phát → ga + ga → điểm đích
- ✅ **Số lượng ga**: Tổng số ga trên tuyến đường
- ✅ **Thời gian ước tính**: Metro + đi bộ (phút)

### 🎨 **Giao diện đẹp**
- Bản đồ tương tác với Leaflet.js
- Design hiện đại, responsive
- Popup thông tin chi tiết cho từng ga
- Animation mượt mà

## 🚀 Cài đặt và chạy

### Yêu cầu hệ thống
- Python 3.7+
- pip (Python package manager)

### Bước 1: Clone hoặc tải project

```bash
cd berlin-metro-real
```

### Bước 2: Cài đặt thư viện Python

```bash
pip install -r requirements.txt
```

Hoặc cài thủ công:

```bash
pip install flask flask-cors requests
```

### Bước 3: Chạy Flask server

```bash
python app.py
```

Server sẽ chạy tại: **http://localhost:5000**

Bạn sẽ thấy output:
```
🚇 Berlin U-Bahn Route Finder API
📍 Loaded 176 stations
🔗 Loaded 175 connections
🚀 Starting server at http://localhost:5000
```

### Bước 4: Mở giao diện web

Mở file `frontend/index.html` bằng trình duyệt hoặc sử dụng Live Server.

## 📖 Hướng dẫn sử dụng

### Tìm đường cơ bản

1. **Nhập điểm bắt đầu**: VD: "Alexanderplatz" hoặc "Brandenburg Gate"
2. **Nhập điểm đến**: VD: "Zoologischer Garten" 
3. **Nhấn "Tìm đường"** hoặc Enter
4. **Xem kết quả**:
   - Số ga trên tuyến
   - Khoảng cách metro (km)
   - Khoảng cách đi bộ (km)
   - Thời gian ước tính (phút)

### Ví dụ tìm kiếm

- `Alexanderplatz` → `Zoologischer Garten`
- `Brandenburg Gate` → `Potsdamer Platz`
- `Hauptbahnhof` → `Friedrichstraße`
- `Kurfürstendamm` → `Warschauer Straße`

### Tips
- Nhập tên ga chính xác hoặc địa điểm nổi tiếng ở Berlin
- Ứng dụng tự động tìm ga gần nhất với địa điểm bạn nhập
- Click vào marker trên bản đồ để xem tên ga

## 🏗️ Cấu trúc project

```
berlin-metro-real/
├── app.py                          # Flask backend API
├── requirements.txt                # Python dependencies
├── backend/
│   ├── data/
│   │   ├── stations.json          # 176 ga tàu với tọa độ
│   │   └── edges.json             # Kết nối giữa các ga
│   ├── algorithms/
│   │   ├── bfs.py                 # Thuật toán BFS
│   │   └── dijkstra.py            # Thuật toán Dijkstra
│   └── graph/
│       └── loader.py              # Load dữ liệu graph
└── frontend/
    ├── index.html                 # Giao diện web
    ├── script.js                  # JavaScript logic
    └── style.css                  # CSS styling
```

## 🔌 API Endpoints

### `GET /route_place`

Tìm đường đi giữa 2 địa điểm.

**Parameters:**
- `start` (string): Điểm bắt đầu
- `end` (string): Điểm kết thúc

**Response:**
```json
{
  "start_station": "Alexanderplatz",
  "end_station": "Zoologischer Garten",
  "path": ["Alexanderplatz", "Klosterstraße", "..."],
  "coords": [[52.52138889, 13.41194444], "..."],
  "metro_distance": 5.67,
  "walk_distance": 0.85,
  "num_stations": 15,
  "total_time": 38,
  "metro_time": 28,
  "walk_time": 10
}
```

### `GET /stations`

Lấy danh sách tất cả các ga.

**Response:**
```json
{
  "total": 176,
  "stations": ["Alexanderplatz", "Zoologischer Garten", "..."]
}
```

## 🧮 Cách tính toán

### Khoảng cách
- Sử dụng **công thức Haversine** để tính khoảng cách thực tế giữa 2 điểm GPS
- Khoảng cách metro = Tổng khoảng cách giữa các ga trên tuyến
- Khoảng cách đi bộ = Khoảng cách từ điểm xuất phát đến ga gần nhất + từ ga cuối đến điểm đích

### Thời gian
- Thời gian metro: **2 phút/ga**
- Thời gian đi bộ: **12 phút/km**
- Tổng thời gian = Thời gian metro + Thời gian đi bộ

### Thuật toán tìm đường
- Sử dụng **BFS (Breadth-First Search)** để tìm đường đi ngắn nhất
- Có thể sử dụng **Dijkstra** cho các trường hợp phức tạp hơn

## 🛠️ Công nghệ sử dụng

### Backend
- **Python 3.7+**
- **Flask**: Web framework
- **Flask-CORS**: Cross-Origin Resource Sharing
- **Requests**: HTTP library

### Frontend
- **HTML5, CSS3, JavaScript**
- **Leaflet.js**: Thư viện bản đồ
- **Leaflet Polyline Decorator**: Vẽ mũi tên trên route

### Data Source
- **Berlin U-Bahn official data**
- 176 ga tàu với tọa độ GPS chính xác
- 9 tuyến U-Bahn (U1-U9)

## 📝 Changelog

### Version 2.0 (Current)
- ✅ Sử dụng dữ liệu thực tế 176 ga Berlin U-Bahn
- ✅ Hiển thị khoảng cách metro và đi bộ
- ✅ Tính thời gian ước tính chi tiết
- ✅ Giao diện đẹp hơn, UX tốt hơn
- ✅ Popup thông tin cho từng ga
- ✅ Loading animation

### Version 1.0
- Dữ liệu giả 120 ga
- Chức năng tìm đường cơ bản

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng:
1. Fork project
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📄 License

MIT License - Xem file LICENSE để biết thêm chi tiết

## 👨‍💻 Tác giả

Berlin U-Bahn Route Finder - Ứng dụng tìm đường với dữ liệu thực tế

---

**Made with ❤️ for Berlin Metro commuters**
