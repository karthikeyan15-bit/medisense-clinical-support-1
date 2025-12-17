from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from .models import User, HealthMetric, RiskAssessment


class AnalyticsEngine:
    """Analytics engine for population-level and individual health analytics."""

    @staticmethod
    def get_population_analytics():
        """
        Get population-level analytics for doctor dashboard.
        
        Returns:
            dict with population statistics
        """
        total_patients = User.query.filter_by(role='individual').count()
        
        all_metrics = HealthMetric.query.all()
        recent_metrics = HealthMetric.query.filter(
            HealthMetric.recorded_at >= datetime.now(timezone.utc) - timedelta(days=30)
        ).all()
        
        all_assessments = RiskAssessment.query.all()
        
        risk_distribution = {
            'low': 0,
            'moderate': 0,
            'high': 0,
        }
        
        for assessment in all_assessments:
            risk_distribution[assessment.risk_level] += 1
        
        avg_systolic = None
        avg_diastolic = None
        avg_heart_rate = None
        
        if all_metrics:
            metrics_with_bp = [m for m in all_metrics if m.systolic_bp and m.diastolic_bp]
            metrics_with_hr = [m for m in all_metrics if m.heart_rate]
            
            if metrics_with_bp:
                avg_systolic = sum(m.systolic_bp for m in metrics_with_bp) / len(metrics_with_bp)
                avg_diastolic = sum(m.diastolic_bp for m in metrics_with_bp) / len(metrics_with_bp)
            
            if metrics_with_hr:
                avg_heart_rate = sum(m.heart_rate for m in metrics_with_hr) / len(metrics_with_hr)
        
        return {
            'total_patients': total_patients,
            'total_metrics_recorded': len(all_metrics),
            'recent_metrics_count': len(recent_metrics),
            'risk_distribution': risk_distribution,
            'average_systolic_bp': round(avg_systolic, 1) if avg_systolic else None,
            'average_diastolic_bp': round(avg_diastolic, 1) if avg_diastolic else None,
            'average_heart_rate': round(avg_heart_rate, 1) if avg_heart_rate else None,
            'timestamp': datetime.now(timezone.utc).isoformat(),
        }

    @staticmethod
    def get_patient_summary(user_id):
        """
        Get summary analytics for a specific patient.
        
        Args:
            user_id: User ID
            
        Returns:
            dict with patient summary, or None if user not found
        """
        user = User.query.get(user_id)
        
        if not user or user.role != 'individual':
            return None
        
        metrics = HealthMetric.query.filter_by(user_id=user_id).order_by(
            HealthMetric.recorded_at.desc()
        ).all()
        
        if not metrics:
            return {
                'user': user.to_dict(),
                'metrics_count': 0,
                'latest_metric': None,
                'latest_assessment': None,
                'trend': None,
            }
        
        latest_metric = metrics[0]
        latest_assessment = RiskAssessment.query.filter_by(
            health_metric_id=latest_metric.id
        ).first()
        
        trend = AnalyticsEngine._calculate_trend(metrics)
        
        metrics_by_month = AnalyticsEngine._group_metrics_by_month(metrics)
        
        return {
            'user': user.to_dict(),
            'metrics_count': len(metrics),
            'latest_metric': latest_metric.to_dict(),
            'latest_assessment': latest_assessment.to_dict() if latest_assessment else None,
            'trend': trend,
            'metrics_by_month': metrics_by_month,
        }

    @staticmethod
    def _calculate_trend(metrics):
        """
        Calculate trends based on recent metrics.
        
        Args:
            metrics: List of HealthMetric instances (ordered by date desc)
            
        Returns:
            dict with trend information
        """
        if len(metrics) < 2:
            return None
        
        recent = metrics[0]
        older = metrics[-1] if len(metrics) > 30 else metrics[-1]
        
        trend = {}
        
        if recent.systolic_bp and older.systolic_bp:
            bp_change = recent.systolic_bp - older.systolic_bp
            trend['systolic_bp_change'] = bp_change
            trend['systolic_bp_trend'] = 'increasing' if bp_change > 0 else 'decreasing'
        
        if recent.weight and older.weight:
            weight_change = recent.weight - older.weight
            trend['weight_change'] = weight_change
            trend['weight_trend'] = 'increasing' if weight_change > 0 else 'decreasing'
        
        if recent.heart_rate and older.heart_rate:
            hr_change = recent.heart_rate - older.heart_rate
            trend['heart_rate_change'] = hr_change
        
        if recent.diastolic_bp and older.diastolic_bp:
            dbp_change = recent.diastolic_bp - older.diastolic_bp
            trend['diastolic_bp_change'] = dbp_change
        
        return trend if trend else None

    @staticmethod
    def _group_metrics_by_month(metrics):
        """
        Group health metrics by month for visualization.
        
        Args:
            metrics: List of HealthMetric instances
            
        Returns:
            dict with monthly grouped metrics
        """
        grouped = {}
        
        for metric in metrics:
            month_key = metric.recorded_at.strftime('%Y-%m')
            
            if month_key not in grouped:
                grouped[month_key] = []
            
            grouped[month_key].append(metric.to_dict())
        
        return grouped

    @staticmethod
    def get_risk_distribution():
        """
        Get risk distribution across all patients.
        
        Returns:
            dict with risk counts by level
        """
        risk_counts = RiskAssessment.query.with_entities(
            RiskAssessment.risk_level,
            func.count(RiskAssessment.id).label('count')
        ).group_by(RiskAssessment.risk_level).all()
        
        distribution = {
            'low': 0,
            'moderate': 0,
            'high': 0,
        }
        
        for level, count in risk_counts:
            distribution[level] = count
        
        return distribution
