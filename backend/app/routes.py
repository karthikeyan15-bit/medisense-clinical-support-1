from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timezone
from .models import User, HealthMetric, RiskAssessment, HealthReport, db
from .auth import (
    token_required, role_required, authenticate_user, create_user,
    generate_token
)
from .risk_engine import RiskEvaluationEngine
from .analytics import AnalyticsEngine

bp = Blueprint('api', __name__, url_prefix='/api')


@bp.route('/auth/register', methods=['POST'])
def register():
    """Register a new user account."""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['email', 'password', 'first_name', 'last_name']):
        return jsonify({'message': 'Missing required fields'}), 400
    
    user = create_user(
        email=data['email'],
        password=data['password'],
        first_name=data['first_name'],
        last_name=data['last_name'],
        role=data.get('role', 'individual'),
        date_of_birth=data.get('date_of_birth'),
    )
    
    if not user:
        return jsonify({'message': 'Email already exists'}), 409
    
    token = generate_token(user.id, user.role)
    
    return jsonify({
        'message': 'User created successfully',
        'user': user.to_dict(),
        'token': token,
    }), 201


@bp.route('/auth/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token."""
    data = request.get_json()
    
    if not data or not all(k in data for k in ['email', 'password']):
        return jsonify({'message': 'Missing email or password'}), 400
    
    user = authenticate_user(data['email'], data['password'])
    
    if not user:
        return jsonify({'message': 'Invalid email or password'}), 401
    
    token = generate_token(user.id, user.role)
    
    return jsonify({
        'user': user.to_dict(),
        'token': token,
    }), 200


@bp.route('/auth/me', methods=['GET'])
@token_required
def get_current_user():
    """Get current authenticated user information."""
    return jsonify(request.current_user.to_dict()), 200


@bp.route('/health-metrics', methods=['POST'])
@token_required
@role_required('individual')
def record_health_metric():
    """Record a new health metric."""
    data = request.get_json()
    
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    metric = HealthMetric(
        user_id=request.current_user.id,
        systolic_bp=data.get('systolic_bp'),
        diastolic_bp=data.get('diastolic_bp'),
        weight=data.get('weight'),
        heart_rate=data.get('heart_rate'),
        notes=data.get('notes'),
        recorded_at=datetime.fromisoformat(data['recorded_at']) if 'recorded_at' in data else datetime.now(timezone.utc),
    )
    
    db.session.add(metric)
    db.session.flush()
    
    assessment = RiskEvaluationEngine.save_assessment(metric)
    db.session.add(assessment)
    db.session.commit()
    
    return jsonify({
        'message': 'Health metric recorded',
        'metric': metric.to_dict(),
        'assessment': assessment.to_dict(),
    }), 201


@bp.route('/health-metrics', methods=['GET'])
@token_required
def get_health_metrics():
    """Get health metrics for current user."""
    if request.current_role == 'individual':
        metrics = HealthMetric.query.filter_by(user_id=request.current_user.id).order_by(
            HealthMetric.recorded_at.desc()
        ).all()
    else:
        user_id = request.args.get('user_id', type=int)
        if not user_id:
            return jsonify({'message': 'user_id parameter required'}), 400
        
        metrics = HealthMetric.query.filter_by(user_id=user_id).order_by(
            HealthMetric.recorded_at.desc()
        ).all()
    
    return jsonify([m.to_dict() for m in metrics]), 200


@bp.route('/health-metrics/<int:metric_id>', methods=['GET'])
@token_required
def get_health_metric(metric_id):
    """Get a specific health metric."""
    metric = HealthMetric.query.get(metric_id)
    
    if not metric:
        return jsonify({'message': 'Metric not found'}), 404
    
    if request.current_role == 'individual' and metric.user_id != request.current_user.id:
        return jsonify({'message': 'Access denied'}), 403
    
    assessment = RiskAssessment.query.filter_by(health_metric_id=metric_id).first()
    
    return jsonify({
        'metric': metric.to_dict(),
        'assessment': assessment.to_dict() if assessment else None,
    }), 200


@bp.route('/health-metrics/<int:metric_id>', methods=['DELETE'])
@token_required
@role_required('individual')
def delete_health_metric(metric_id):
    """Delete a health metric."""
    metric = HealthMetric.query.get(metric_id)
    
    if not metric:
        return jsonify({'message': 'Metric not found'}), 404
    
    if metric.user_id != request.current_user.id:
        return jsonify({'message': 'Access denied'}), 403
    
    db.session.delete(metric)
    db.session.commit()
    
    return jsonify({'message': 'Metric deleted'}), 200


@bp.route('/risk-assessments', methods=['GET'])
@token_required
def get_risk_assessments():
    """Get risk assessments."""
    if request.current_role == 'individual':
        metrics = HealthMetric.query.filter_by(user_id=request.current_user.id).all()
        metric_ids = [m.id for m in metrics]
        assessments = RiskAssessment.query.filter(
            RiskAssessment.health_metric_id.in_(metric_ids)
        ).order_by(RiskAssessment.created_at.desc()).all()
    else:
        user_id = request.args.get('user_id', type=int)
        if not user_id:
            return jsonify({'message': 'user_id parameter required'}), 400
        
        metrics = HealthMetric.query.filter_by(user_id=user_id).all()
        metric_ids = [m.id for m in metrics]
        assessments = RiskAssessment.query.filter(
            RiskAssessment.health_metric_id.in_(metric_ids)
        ).order_by(RiskAssessment.created_at.desc()).all()
    
    return jsonify([a.to_dict() for a in assessments]), 200


@bp.route('/analytics/dashboard', methods=['GET'])
@token_required
@role_required('doctor')
def get_dashboard_analytics():
    """Get population-level analytics for doctor dashboard."""
    analytics = AnalyticsEngine.get_population_analytics()
    
    return jsonify(analytics), 200


@bp.route('/analytics/patient-summary/<int:user_id>', methods=['GET'])
@token_required
@role_required('doctor')
def get_patient_summary(user_id):
    """Get summary analytics for a specific patient."""
    summary = AnalyticsEngine.get_patient_summary(user_id)
    
    if not summary:
        return jsonify({'message': 'Patient not found'}), 404
    
    return jsonify(summary), 200


@bp.route('/users', methods=['GET'])
@token_required
@role_required('doctor')
def get_all_users():
    """Get list of all users (for doctor dashboard)."""
    users = User.query.filter_by(role='individual').all()
    
    users_data = []
    for user in users:
        latest_metric = HealthMetric.query.filter_by(user_id=user.id).order_by(
            HealthMetric.recorded_at.desc()
        ).first()
        
        latest_assessment = None
        if latest_metric:
            latest_assessment = RiskAssessment.query.filter_by(
                health_metric_id=latest_metric.id
            ).first()
        
        user_dict = user.to_dict()
        user_dict['latest_metric'] = latest_metric.to_dict() if latest_metric else None
        user_dict['latest_assessment'] = latest_assessment.to_dict() if latest_assessment else None
        
        users_data.append(user_dict)
    
    return jsonify(users_data), 200


@bp.route('/health/error', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'ok'}), 200
