"""
Authentication & Authorization
- JWT Token based
- 2 roles: user, admin
"""

import jwt
import hashlib
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify

SECRET_KEY = 'berlin-metro-secret-2024'
JWT_EXPIRATION_HOURS = 24

def hash_password(password):
    """Hash password với SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_token(user_id, username, role):
    """Tạo JWT token"""
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def decode_token(token):
    """Decode JWT token"""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
    except:
        return None

def token_required(f):
    """Decorator: yêu cầu đăng nhập"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if not token:
            return jsonify({'error': 'Vui lòng đăng nhập'}), 401
        
        payload = decode_token(token)
        if not payload:
            return jsonify({'error': 'Token không hợp lệ'}), 401
        
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator: yêu cầu quyền admin"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if not token:
            return jsonify({'error': 'Vui lòng đăng nhập'}), 401
        
        payload = decode_token(token)
        if not payload:
            return jsonify({'error': 'Token không hợp lệ'}), 401
        
        if payload.get('role') != 'admin':
            return jsonify({'error': 'Chỉ admin mới có quyền truy cập'}), 403
        
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated
