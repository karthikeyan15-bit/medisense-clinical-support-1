import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import request, jsonify, current_app
from .models import User, db


def generate_token(user_id, role='individual', expires_in=86400):
    """
    Generate JWT token for user.
    
    Args:
        user_id: User ID
        role: User role (individual or doctor)
        expires_in: Token expiration time in seconds (default: 24 hours)
        
    Returns:
        JWT token string
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.now(timezone.utc) + timedelta(seconds=expires_in),
        'iat': datetime.now(timezone.utc),
    }
    
    token = jwt.encode(
        payload,
        current_app.config['SECRET_KEY'],
        algorithm='HS256'
    )
    
    return token


def verify_token(token):
    """
    Verify JWT token and extract payload.
    
    Args:
        token: JWT token string
        
    Returns:
        dict with token payload if valid, None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            current_app.config['SECRET_KEY'],
            algorithms=['HS256']
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def token_required(f):
    """
    Decorator to require valid JWT token for endpoint.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'message': 'Invalid or expired token'}), 401
        
        user = User.query.get(payload['user_id'])
        if not user:
            return jsonify({'message': 'User not found'}), 401
        
        request.current_user = user
        request.current_role = payload['role']
        
        return f(*args, **kwargs)
    
    return decorated


def role_required(*allowed_roles):
    """
    Decorator to require specific user roles.
    Must be used after token_required decorator.
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'current_role'):
                return jsonify({'message': 'Role information not found'}), 403
            
            if request.current_role not in allowed_roles:
                return jsonify({'message': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        
        return decorated
    
    return decorator


def create_user(email, password, first_name, last_name, role='individual', date_of_birth=None):
    """
    Create a new user account.
    
    Args:
        email: User email
        password: User password (will be hashed)
        first_name: User first name
        last_name: User last name
        role: User role (individual or doctor)
        date_of_birth: User date of birth (optional, for individuals)
        
    Returns:
        User instance if successful, None if email already exists
    """
    if User.query.filter_by(email=email).first():
        return None
    
    user = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        role=role,
        date_of_birth=date_of_birth,
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    return user


def authenticate_user(email, password):
    """
    Authenticate user with email and password.
    
    Args:
        email: User email
        password: User password
        
    Returns:
        User instance if authentication succeeds, None otherwise
    """
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return None
    
    return user
