"""Initialize the database with sample data for testing."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, User, HealthMetric
from app.risk_engine import RiskEvaluationEngine
from datetime import datetime, date, timedelta, timezone


def init_database():
    """Initialize database with tables and sample data."""
    app = create_app('development')

    with app.app_context():
        db.create_all()
        print("✓ Database tables created")

        existing_user = User.query.filter_by(email='john@example.com').first()
        if not existing_user:
            john = User(
                email='john@example.com',
                first_name='John',
                last_name='Doe',
                role='individual',
                date_of_birth=date(1990, 5, 15),
            )
            john.set_password('password123')
            db.session.add(john)
            db.session.flush()

            jane = User(
                email='jane@example.com',
                first_name='Jane',
                last_name='Smith',
                role='individual',
                date_of_birth=date(1988, 3, 20),
            )
            jane.set_password('password123')
            db.session.add(jane)
            db.session.flush()

            doctor = User(
                email='doctor@example.com',
                first_name='Dr.',
                last_name='Johnson',
                role='doctor',
            )
            doctor.set_password('password123')
            db.session.add(doctor)
            db.session.commit()

            print("✓ Sample users created")

            metrics_data = [
                {'systolic_bp': 120, 'diastolic_bp': 80, 'weight': 75.0, 'heart_rate': 72},
                {'systolic_bp': 125, 'diastolic_bp': 82, 'weight': 75.5, 'heart_rate': 73},
                {'systolic_bp': 130, 'diastolic_bp': 85, 'weight': 76.0, 'heart_rate': 74},
                {'systolic_bp': 135, 'diastolic_bp': 87, 'weight': 76.5, 'heart_rate': 75},
                {'systolic_bp': 140, 'diastolic_bp': 90, 'weight': 77.0, 'heart_rate': 76},
            ]

            now = datetime.now(timezone.utc)
            for i, data in enumerate(metrics_data):
                metric = HealthMetric(
                    user_id=john.id,
                    systolic_bp=data['systolic_bp'],
                    diastolic_bp=data['diastolic_bp'],
                    weight=data['weight'],
                    heart_rate=data['heart_rate'],
                    notes=f'Metric {i+1}',
                    recorded_at=now - timedelta(days=len(metrics_data) - i - 1),
                )
                db.session.add(metric)
                db.session.flush()

                assessment = RiskEvaluationEngine.save_assessment(metric)
                db.session.add(assessment)

            db.session.commit()
            print(f"✓ Sample health metrics created ({len(metrics_data)} metrics)")

            for data in [
                {'systolic_bp': 118, 'diastolic_bp': 78, 'weight': 65.0, 'heart_rate': 68},
                {'systolic_bp': 120, 'diastolic_bp': 79, 'weight': 65.2, 'heart_rate': 69},
            ]:
                metric = HealthMetric(
                    user_id=jane.id,
                    systolic_bp=data['systolic_bp'],
                    diastolic_bp=data['diastolic_bp'],
                    weight=data['weight'],
                    heart_rate=data['heart_rate'],
                    recorded_at=now - timedelta(days=1),
                )
                db.session.add(metric)
                db.session.flush()

                assessment = RiskEvaluationEngine.save_assessment(metric)
                db.session.add(assessment)

            db.session.commit()
            print("✓ Sample metrics for second user created")
        else:
            print("✓ Database already initialized with sample data")


if __name__ == '__main__':
    init_database()
    print("\n✓ Database initialization complete!")
