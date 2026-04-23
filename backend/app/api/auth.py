from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from pydantic import BaseModel, ValidationError, EmailStr
from app import db
from app.models import User
from app.api import api_bp

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str

@api_bp.route('/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = RegisterRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.errors()}), 400
    
    # Check if user already exists
    if User.query.filter_by(email=data.email.lower()).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    try:
        user = User(email=data.email, password=data.password, name=data.name)
        db.session.add(user)
        db.session.commit()
        
        access_token = user.generate_access_token()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict(),
            'access_token': access_token
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed'}), 500

@api_bp.route('/auth/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token"""
    try:
        data = LoginRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.errors()}), 400
    
    user = User.query.filter_by(email=data.email.lower()).first()
    
    if not user or not user.check_password(data.password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    access_token = user.generate_access_token()
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': access_token
    })

@api_bp.route('/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user information"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'user': user.to_dict()
    })
