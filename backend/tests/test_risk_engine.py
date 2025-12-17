"""Tests for the risk evaluation engine."""
import unittest
from datetime import datetime, date, timezone
from app import create_app
from app.models import db, User, HealthMetric
from app.risk_engine import RiskEvaluationEngine


class RiskEngineTestCase(unittest.TestCase):
    """Test cases for RiskEvaluationEngine."""

    def setUp(self):
        """Set up test fixtures."""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self.user = User(
            email='test@example.com',
            first_name='Test',
            last_name='User',
            role='individual',
            date_of_birth=date(1990, 5, 15),
        )
        self.user.set_password('password')
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        """Clean up after tests."""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_blood_pressure_normal(self):
        """Test normal blood pressure assessment."""
        metric = HealthMetric(
            user_id=self.user.id,
            systolic_bp=115,
            diastolic_bp=75,
            weight=70.0,
            heart_rate=70,
            recorded_at=datetime.now(timezone.utc),
        )
        db.session.add(metric)
        db.session.commit()

        assessment = RiskEvaluationEngine.calculate_risk(self.user, metric)

        self.assertEqual(assessment['risk_level'], 'low')
        self.assertLess(assessment['risk_score'], 30)

    def test_blood_pressure_elevated(self):
        """Test elevated blood pressure assessment."""
        metric = HealthMetric(
            user_id=self.user.id,
            systolic_bp=135,
            diastolic_bp=85,
            weight=70.0,
            heart_rate=70,
            recorded_at=datetime.now(timezone.utc),
        )
        db.session.add(metric)
        db.session.commit()

        assessment = RiskEvaluationEngine.calculate_risk(self.user, metric)

        self.assertEqual(assessment['risk_level'], 'low')
        self.assertGreaterEqual(assessment['risk_score'], 20)

    def test_blood_pressure_stage2(self):
        """Test stage 2 hypertension assessment."""
        metric = HealthMetric(
            user_id=self.user.id,
            systolic_bp=145,
            diastolic_bp=95,
            weight=70.0,
            heart_rate=70,
            recorded_at=datetime.now(timezone.utc),
        )
        db.session.add(metric)
        db.session.commit()

        assessment = RiskEvaluationEngine.calculate_risk(self.user, metric)

        self.assertEqual(assessment['risk_level'], 'moderate')

    def test_age_weighting(self):
        """Test age-based weighting."""
        older_user = User(
            email='older@example.com',
            first_name='Older',
            last_name='User',
            role='individual',
            date_of_birth=date(1950, 5, 15),
        )
        older_user.set_password('password')
        db.session.add(older_user)
        db.session.commit()

        metric = HealthMetric(
            user_id=older_user.id,
            systolic_bp=130,
            diastolic_bp=85,
            weight=70.0,
            heart_rate=70,
            recorded_at=datetime.now(timezone.utc),
        )
        db.session.add(metric)
        db.session.commit()

        assessment = RiskEvaluationEngine.calculate_risk(older_user, metric)

        self.assertGreater(assessment['risk_score'], 20)

    def test_calculate_age(self):
        """Test age calculation."""
        born = date(1990, 5, 15)
        age = RiskEvaluationEngine._calculate_age(born)

        self.assertGreaterEqual(age, 33)

    def test_risk_level_determination(self):
        """Test risk level determination."""
        self.assertEqual(
            RiskEvaluationEngine._determine_risk_level(15),
            'low'
        )
        self.assertEqual(
            RiskEvaluationEngine._determine_risk_level(45),
            'moderate'
        )
        self.assertEqual(
            RiskEvaluationEngine._determine_risk_level(75),
            'high'
        )


if __name__ == '__main__':
    unittest.main()
