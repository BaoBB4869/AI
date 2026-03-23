# Berlin U-Bahn Route Finder - Hệ thống Phân quyền

## 🔐 Tài khoản Demo

### Admin
- **Username:** `admin`
- **Password:** `admin`
- **Quyền:** Quản lý users + Tìm đường

### User
- **Username:** `user`
- **Password:** `user`
- **Quyền:** Chỉ tìm đường

## 🚀 Hướng dẫn sử dụng

### 1. Chạy server
```bash
pip install -r requirements.txt
python app.py
```

### 2. Truy cập ứng dụng
- **Trang đăng nhập:** http://localhost:5000/frontend/login.html
- **Trang tìm đường:** http://localhost:5000/frontend/index.html (cần đăng nhập)
- **Admin panel:** http://localhost:5000/frontend/admin.html (chỉ admin)

## 📋 Chức năng theo Role

### 👤 **User (Người dùng)**
✅ Tìm đường giữa 2 địa điểm  
✅ Xem 3 tuyến đường tối ưu (BFS, Dijkstra, A*)  
✅ Xem bản đồ tương tác  
❌ Không quản lý users  

### 👑 **Admin (Quản trị viên)**
✅ Tất cả quyền của User  
✅ Xem danh sách tất cả users  
✅ Xóa users  
✅ Truy cập Admin Panel  

## 🔑 Luồng xác thực

```
1. User mở login.html
2. Nhập username/password
3. Server tạo JWT token
4. Frontend lưu token vào localStorage
5. Mỗi request đính kèm token trong header
6. Server verify token và kiểm tra role
```

## 📁 Files liên quan

- `backend/auth.py` - JWT authentication logic
- `backend/data/users.json` - Database users
- `frontend/login.html` - Trang login/register
- `frontend/admin.html` - Admin panel
- `app.py` - Auth APIs (/login, /register, /me, /admin/*)

## 🛡️ Bảo mật

- Password được hash bằng SHA256
- JWT token hết hạn sau 24h
- Admin routes được bảo vệ bởi `@admin_required`
- Token được gửi qua Authorization header

## 📝 Test

1. **Test đăng ký:**
   - Mở login.html
   - Click tab "Đăng ký"
   - Tạo user mới → Role tự động là "user"

2. **Test phân quyền:**
   - Login với user thường → Không thấy link "Admin Panel"
   - Login với admin → Thấy link "Admin Panel"
   - Truy cập admin.html với user thường → Redirect về login

3. **Test quản lý users (Admin only):**
   - Login với admin
   - Vào Admin Panel
   - Xem danh sách users
   - Xóa user (không thể xóa chính mình)
