from datetime import datetime, timedelta, timezone
from .models import HealthMetric, RiskAssessment


class RiskEvaluationEngine:
    """
    Rule-based clinical risk evaluation engine.
    
    Risk assessment considers:
    - Blood pressure thresholds
    - Age-based weighting
    - Historical trend direction
    
    Risk categories:
    - Low Risk: score < 30
    - Moderate Risk: score 30-60
    - High Risk: score > 60
    """

    # Blood pressure thresholds (WHO/AHA guidelines)
    BP_THRESHOLDS = {
        'normal': {'systolic': 120, 'diastolic': 80},
        'elevated': {'systolic': 130, 'diastolic': 80},
        'stage_1': {'systolic': 140, 'diastolic': 90},
        'stage_2': {'systolic': 180, 'diastolic': 120},
    }

    @staticmethod
    def calculate_risk(user, health_metric):
        """
        Calculate risk score for a given health metric.
        
        Args:
            user: User model instance
            health_metric: HealthMetric model instance
            
        Returns:
            dict with risk_level, risk_score, and factors
        """
        risk_score = 0
        factors = {}

        # Calculate age
        if user.date_of_birth:
            age = RiskEvaluationEngine._calculate_age(user.date_of_birth)
            factors['age'] = age
        else:
            age = None

        # Blood pressure assessment
        if health_metric.systolic_bp and health_metric.diastolic_bp:
            bp_score = RiskEvaluationEngine._assess_blood_pressure(
                health_metric.systolic_bp,
                health_metric.diastolic_bp
            )
            risk_score += bp_score
            factors['bp_score'] = bp_score
            factors['systolic_bp'] = health_metric.systolic_bp
            factors['diastolic_bp'] = health_metric.diastolic_bp

        # Age-based weighting
        if age:
            age_weight = RiskEvaluationEngine._get_age_weight(age)
            risk_score = risk_score * age_weight
            factors['age_weight'] = age_weight

        # Historical trend analysis
        if health_metric.user_id:
            trend_score = RiskEvaluationEngine._assess_trend(
                health_metric.user_id,
                health_metric.recorded_at
            )
            risk_score += trend_score
            factors['trend_score'] = trend_score

        # Cap risk score at 100
        risk_score = min(risk_score, 100)

        # Determine risk level
        risk_level = RiskEvaluationEngine._determine_risk_level(risk_score)

        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'factors': factors,
        }

    @staticmethod
    def _calculate_age(date_of_birth):
        """Calculate age in years from date of birth."""
        today = datetime.now(timezone.utc).date()
        age = today.year - date_of_birth.year
        if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
            age -= 1
        return age

    @staticmethod
    def _assess_blood_pressure(systolic, diastolic):
        """
        Assess blood pressure and return risk contribution (0-50 points).
        """
        score = 0

        if systolic >= 180 or diastolic >= 120:
            score = 50
        elif systolic >= 140 or diastolic >= 90:
            score = 35
        elif systolic >= 130 or diastolic >= 80:
            score = 20
        elif systolic >= 120:
            score = 10
        else:
            score = 0

        return score

    @staticmethod
    def _get_age_weight(age):
        """
        Get age-based weighting factor.
        Risk increases with age.
        """
        if age < 18:
            return 0.8
        elif age < 30:
            return 0.9
        elif age < 40:
            return 1.0
        elif age < 50:
            return 1.1
        elif age < 60:
            return 1.2
        elif age < 70:
            return 1.3
        else:
            return 1.4

    @staticmethod
    def _assess_trend(user_id, current_date):
        """
        Assess historical trend and return risk contribution (0-20 points).
        
        Looks at metrics from the past 90 days to determine if there's
        a worsening trend.
        """
        start_date = current_date - timedelta(days=90)

        previous_metrics = HealthMetric.query.filter(
            HealthMetric.user_id == user_id,
            HealthMetric.recorded_at < current_date,
            HealthMetric.recorded_at >= start_date,
        ).order_by(HealthMetric.recorded_at.desc()).all()

        if len(previous_metrics) < 2:
            return 0

        recent = previous_metrics[0]
        older = previous_metrics[-1]

        trend_score = 0

        if (recent.systolic_bp and older.systolic_bp and
                recent.systolic_bp > older.systolic_bp):
            bp_increase = recent.systolic_bp - older.systolic_bp
            trend_score += min(bp_increase / 10, 10)

        if recent.weight and older.weight:
            weight_increase = recent.weight - older.weight
            if weight_increase > 5:
                trend_score += 5

        return min(trend_score, 20)

    @staticmethod
    def _determine_risk_level(risk_score):
        """Determine risk category based on score."""
        if risk_score < 30:
            return 'low'
        elif risk_score < 60:
            return 'moderate'
        else:
            return 'high'

    @staticmethod
    def save_assessment(health_metric):
        """
        Save risk assessment to database.
        
        Args:
            health_metric: HealthMetric instance
        """
        user = health_metric.user
        assessment_data = RiskEvaluationEngine.calculate_risk(user, health_metric)

        assessment = RiskAssessment(
            health_metric_id=health_metric.id,
            risk_level=assessment_data['risk_level'],
            risk_score=assessment_data['risk_score'],
            factors=assessment_data['factors'],
        )

        return assessment
