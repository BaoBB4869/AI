// Check authentication
window.addEventListener('load', () => {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (!token) {
        window.location.href = 'login.html';
        return;
    }
    
    // Display user info in dropdown
    if (user.username) {
        document.getElementById('user-name-display').textContent = user.username;
        document.getElementById('user-fullname').textContent = user.username;
        
        const roleBadge = document.getElementById('user-role-badge');
        if (user.role === 'admin') {
            roleBadge.textContent = '👑 Admin';
            roleBadge.className = 'user-role-badge role-admin';
            document.getElementById('admin-link').style.display = 'flex';
        } else {
            roleBadge.textContent = '👤 User';
            roleBadge.className = 'user-role-badge role-user';
        }
    }
});

function toggleUserMenu() {
    const dropdown = document.getElementById('user-dropdown');
    const btn = document.getElementById('user-menu-btn');
    
    dropdown.classList.toggle('show');
    btn.classList.toggle('active');
}

// Close dropdown when clicking outside
document.addEventListener('click', (event) => {
    const userMenu = document.querySelector('.user-menu');
    const dropdown = document.getElementById('user-dropdown');
    const btn = document.getElementById('user-menu-btn');
    
    if (userMenu && !userMenu.contains(event.target)) {
        dropdown.classList.remove('show');
        btn.classList.remove('active');
    }
});

function logout() {
    if (confirm('Bạn có chắc muốn đăng xuất?')) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = 'login.html';
    }
}

// Khởi tạo bản đồ Berlin
var map = L.map('map').setView([52.52, 13.40], 12);

// Thêm tile layer (CartoDB Light)
L.tileLayer(
    'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',
    {
        attribution: '© OpenStreetMap contributors © CARTO',
        maxZoom: 19
    }
).addTo(map);

// Custom icons
var startIcon = L.icon({
    iconUrl: "https://maps.google.com/mapfiles/ms/icons/green-dot.png",
    iconSize: [32, 32],
    iconAnchor: [16, 32],
    popupAnchor: [0, -32]
});

var endIcon = L.icon({
    iconUrl: "https://maps.google.com/mapfiles/ms/icons/red-dot.png",
    iconSize: [32, 32],
    iconAnchor: [16, 32],
    popupAnchor: [0, -32]
});

// Biến lưu trữ layers
var routeLine = null;
var arrowDecorator = null;
var markers = [];
var startMarker = null;
var endMarker = null;
var walkingLines = [];  // Thêm để lưu đường đi bộ

/**
 * Tìm đường đi
 */
async function searchRoute() {
    
    let start = document.getElementById("start").value.trim();
    let end = document.getElementById("end").value.trim();

    if (!start || !end) {
        showError("Vui lòng nhập điểm bắt đầu và điểm đến!");
        return;
    }

    // Hiển thị loading
    showLoading(true);

    try {
        let res = await fetch(
            `http://127.0.0.1:5000/route_place?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`
        );

        let data = await res.json();

        if (data.error) {
            showError(data.error);
            return;
        }

        showRoutes(data);
        
    } catch (error) {
        showError("Không thể kết nối đến server! Đảm bảo Flask đang chạy.");
        console.error(error);
    } finally {
        showLoading(false);
    }
}

/**
 * Hiển thị thông tin các tuyến đường (compact như Google Maps)
 */
function showRoutes(data) {
    
    let container = document.getElementById("routes");
    container.innerHTML = "";

    // Hiển thị xác nhận địa điểm tìm được
    if (data.start_place || data.end_place) {
        let confirmation = document.createElement("div");
        confirmation.className = "location-confirmation";
        confirmation.innerHTML = `
            <div class="confirmation-title">✓ Đã tìm thấy địa điểm:</div>
            ${data.start_place ? `<div class="confirmation-item">📍 <strong>Từ:</strong> ${truncateText(data.start_place, 50)}</div>` : ''}
            ${data.end_place ? `<div class="confirmation-item">🎯 <strong>Đến:</strong> ${truncateText(data.end_place, 50)}</div>` : ''}
        `;
        container.appendChild(confirmation);
    }

    // Thông báo số route
    let routeCountMsg = document.createElement("div");
    routeCountMsg.className = "route-count-header";
    if (data.unique_routes_count === 1) {
        routeCountMsg.innerHTML = `
            <strong>1 tuyến đường</strong>
            <span>(Cả 3 thuật toán đều cho kết quả giống nhau)</span>
        `;
    } else {
        routeCountMsg.innerHTML = `
            <strong>${data.unique_routes_count} tuyến đường</strong>
            <span>(Đã phân tích bằng 3 thuật toán)</span>
        `;
    }
    container.appendChild(routeCountMsg);

    // Hiển thị từng tuyến đường dạng COMPACT
    data.routes.forEach((route, index) => {
        let card = document.createElement("div");
        card.className = "route-card-compact";
        card.style.borderLeft = `4px solid ${route.color}`;
        
        // Click để expand
        card.onclick = () => toggleRouteDetails(index);

        card.innerHTML = `
            <div class="route-compact-header">
                <div class="route-compact-left">
                    <div class="route-number-small" style="background: ${route.color}">${index + 1}</div>
                    <div class="route-compact-info">
                        <div class="route-compact-time">~${route.total_time} phút</div>
                        <div class="route-compact-meta">${route.num_stations} ga • ${route.metro_distance} km</div>
                    </div>
                </div>
                <div class="route-compact-right">
                    <span class="expand-icon" id="expand-icon-${index}">▼</span>
                </div>
            </div>
            
            <div class="route-details" id="route-details-${index}" style="display: none;">
                <div class="route-details-header">
                    <strong>${route.algorithm || 'Tuyến ' + (index + 1)}</strong>
                    <span class="route-description">${route.description}</span>
                </div>
                
                ${route.algorithms_used && route.algorithms_used.length > 0 ? 
                    `<div class="algo-badge">✓ ${route.algorithms_used.join(', ')}</div>` : ''}
                
                <div class="journey-steps-detail">
                    <div class="step-detail">
                        <div class="step-number">1</div>
                        <div class="step-content-detail">
                            <div class="step-title">Đi bộ đến ga</div>
                            <div class="step-desc">${data.start_walk_dist} km → <strong>${data.start_station}</strong></div>
                            <div class="step-time">~${Math.round(data.start_walk_dist * 12)} phút</div>
                        </div>
                    </div>
                    
                    <div class="step-detail">
                        <div class="step-number">2</div>
                        <div class="step-content-detail">
                            <div class="step-title">Đi tàu điện ngầm</div>
                            <div class="step-desc"><strong>${data.start_station}</strong> → <strong>${data.end_station}</strong></div>
                            <div class="step-time">${route.num_stations} ga • ~${route.metro_time} phút</div>
                        </div>
                    </div>
                    
                    <div class="step-detail">
                        <div class="step-number">3</div>
                        <div class="step-content-detail">
                            <div class="step-title">Đi bộ đến đích</div>
                            <div class="step-desc">${data.end_walk_dist} km từ <strong>${data.end_station}</strong></div>
                            <div class="step-time">~${Math.round(data.end_walk_dist * 12)} phút</div>
                        </div>
                    </div>
                </div>
                
                <div class="route-stats-detail">
                    <div class="stat-item-detail">
                        <span class="stat-label-detail">Tàu điện ngầm:</span>
                        <span class="stat-value-detail">${route.metro_distance} km</span>
                    </div>
                    <div class="stat-item-detail">
                        <span class="stat-label-detail">Đi bộ:</span>
                        <span class="stat-value-detail">${route.walk_distance} km</span>
                    </div>
                    <div class="stat-item-detail">
                        <span class="stat-label-detail">Tổng thời gian:</span>
                        <span class="stat-value-detail">~${route.total_time} phút</span>
                    </div>
                </div>
                
                <button class="view-route-btn-detail" onclick="event.stopPropagation(); drawRoute(${index})" style="background: ${route.color}">
                    <span>Xem trên bản đồ</span>
                    <span>🗺️</span>
                </button>
            </div>
        `;

        container.appendChild(card);
    });
    
    // Lưu data để sử dụng sau
    window.currentRoutesData = data;
    
    // Tự động mở route đầu tiên và vẽ lên map
    if (data.routes.length > 0) {
        setTimeout(() => {
            toggleRouteDetails(0);
            drawRoute(0);
        }, 100);
    }
}

/**
 * Toggle hiển thị chi tiết route (như Google Maps)
 */
function toggleRouteDetails(index) {
    const details = document.getElementById(`route-details-${index}`);
    const icon = document.getElementById(`expand-icon-${index}`);
    
    // Đóng tất cả các route khác
    document.querySelectorAll('.route-details').forEach((detail, idx) => {
        if (idx !== index) {
            detail.style.display = 'none';
            const otherIcon = document.getElementById(`expand-icon-${idx}`);
            if (otherIcon) otherIcon.textContent = '▼';
        }
    });
    
    // Toggle route hiện tại
    if (details.style.display === 'none') {
        details.style.display = 'block';
        icon.textContent = '▲';
        drawRoute(index);
    } else {
        details.style.display = 'none';
        icon.textContent = '▼';
    }
    
    // Highlight card được chọn
    document.querySelectorAll('.route-card-compact').forEach((card, idx) => {
        if (idx === index && details.style.display === 'block') {
            card.classList.add('active');
        } else {
            card.classList.remove('active');
        }
    });
}

/**
 * Cắt ngắn text dài
 */
function truncateText(text, maxLength) {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

/**
 * Vẽ tuyến đường lên bản đồ
 */
function drawRoute(routeIndex) {
    
    if (!window.currentRoutesData || !window.currentRoutesData.routes[routeIndex]) {
        return;
    }
    
    const data = window.currentRoutesData;
    const route = data.routes[routeIndex];

    // Xóa route cũ
    clearRoute();

    // Vẽ đường đi metro (chính)
    routeLine = L.polyline(route.coords, {
        color: route.color,
        weight: 6,
        opacity: 0.9,
        smoothFactor: 1
    }).addTo(map);

    // Thêm mũi tên chỉ hướng
    arrowDecorator = L.polylineDecorator(routeLine, {
        patterns: [
            {
                offset: 25,
                repeat: 80,
                symbol: L.Symbol.arrowHead({
                    pixelSize: 12,
                    pathOptions: { 
                        color: route.color, 
                        fillOpacity: 1, 
                        weight: 2 
                    }
                })
            }
        ]
    }).addTo(map);

    // Vẽ marker các ga trung gian
    route.coords.forEach((c, index) => {
        let marker = L.circleMarker(c, {
            radius: 5,
            color: route.color,
            fillColor: "#ffffff",
            fillOpacity: 1,
            weight: 2
        }).addTo(map);

        // Popup hiển thị tên ga
        if (route.path && route.path[index]) {
            marker.bindPopup(`
                <div class="station-popup">
                    <strong>${route.path[index]}</strong>
                    <div style="font-size: 11px; color: #666; margin-top: 4px;">
                        Ga số ${index + 1}/${route.num_stations}
                    </div>
                    <div style="font-size: 10px; color: ${route.color}; margin-top: 2px; font-weight: 600;">
                        ${route.algorithm}
                    </div>
                </div>
            `);
        }

        markers.push(marker);
    });

    // Marker điểm bắt đầu (ga đầu tiên)
    startMarker = L.marker(route.coords[0], {
        icon: startIcon
    }).addTo(map);
    
    startMarker.bindPopup(`
        <div class="station-popup">
            <strong>🟢 Ga bắt đầu</strong><br>
            <div style="margin-top: 6px;">${data.start_station}</div>
            <div style="font-size: 11px; color: #666; margin-top: 4px;">
                Đi bộ ${data.start_walk_dist} km để đến ga này
            </div>
        </div>
    `);

    // Marker điểm kết thúc (ga cuối cùng)
    endMarker = L.marker(
        route.coords[route.coords.length - 1],
        { icon: endIcon }
    ).addTo(map);
    
    endMarker.bindPopup(`
        <div class="station-popup">
            <strong>🔴 Ga đến</strong><br>
            <div style="margin-top: 6px;">${data.end_station}</div>
            <div style="font-size: 11px; color: #666; margin-top: 4px;">
                Đi bộ ${data.end_walk_dist} km từ ga này đến đích
            </div>
        </div>
    `);

    // Zoom tới route với padding
    map.fitBounds(routeLine.getBounds(), { 
        padding: [60, 60],
        maxZoom: 14
    });
    
    // Highlight route card được chọn
    document.querySelectorAll('.route-card').forEach((card, idx) => {
        if (idx === routeIndex) {
            card.style.background = '#f8f9fa';
        } else {
            card.style.background = 'white';
        }
    });
}

/**
 * Xóa route cũ
 */
function clearRoute() {
    if (routeLine) {
        map.removeLayer(routeLine);
        routeLine = null;
    }

    if (arrowDecorator) {
        map.removeLayer(arrowDecorator);
        arrowDecorator = null;
    }

    if (startMarker) {
        map.removeLayer(startMarker);
        startMarker = null;
    }

    if (endMarker) {
        map.removeLayer(endMarker);
        endMarker = null;
    }

    markers.forEach(m => map.removeLayer(m));
    markers = [];
    
    walkingLines.forEach(line => map.removeLayer(line));
    walkingLines = [];
}

/**
 * Hiển thị loading
 */
function showLoading(show) {
    let loading = document.getElementById("loading");
    loading.style.display = show ? "flex" : "none";
}

/**
 * Hiển thị lỗi
 */
function showError(message) {
    alert(message);
}

// Event listeners
document.getElementById("start").addEventListener("keypress", function(e) {
    if (e.key === "Enter") searchRoute();
});

document.getElementById("end").addEventListener("keypress", function(e) {
    if (e.key === "Enter") searchRoute();
});

// Hiển thị thông báo chào mừng
console.log("🚇 Berlin U-Bahn Route Finder");
console.log("📍 176 ga tàu điện ngầm");
console.log("🔗 9 tuyến U-Bahn: U1-U9");
