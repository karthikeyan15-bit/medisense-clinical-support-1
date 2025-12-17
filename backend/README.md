# MediSense Backend

A Python-based healthcare analytics and clinical decision support system backend.

## Features

- User authentication with JWT tokens
- Role-based access control (Individual and Doctor roles)
- Health metric recording and tracking
- Rule-based clinical risk evaluation
- Population-level analytics for healthcare professionals
- Secure data storage

## Setup

### Prerequisites

- Python 3.8+
- pip

### Installation

1. Install dependencies:

```bash
pip install -r ../requirements.txt
```

2. Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

3. Run the Flask application:

```bash
python run.py
```

The API will be available at `http://localhost:5000`.

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user information

### Health Metrics (Individual)

- `POST /api/health-metrics` - Record a new health metric
- `GET /api/health-metrics` - Get user's health metrics
- `GET /api/health-metrics/<id>` - Get specific metric with risk assessment
- `DELETE /api/health-metrics/<id>` - Delete a metric

### Risk Assessment

- `GET /api/risk-assessments` - Get risk assessments for user

### Doctor Dashboard

- `GET /api/analytics/dashboard` - Get population analytics
- `GET /api/analytics/patient-summary/<user_id>` - Get patient summary
- `GET /api/users` - Get list of all users

## Risk Evaluation

The risk engine evaluates health metrics based on:

- Blood pressure thresholds (WHO/AHA guidelines)
- Age-based weighting
- Historical trend analysis

Risk levels:
- **Low Risk**: Score < 30
- **Moderate Risk**: Score 30-60
- **High Risk**: Score > 60

## Database Models

- **User**: User accounts with authentication
- **HealthMetric**: Individual health measurements
- **RiskAssessment**: Risk evaluations for each metric
- **HealthReport**: Generated health reports

## Architecture

```
backend/
├── app/
│   ├── __init__.py       # Flask app factory
│   ├── models.py         # SQLAlchemy models
│   ├── auth.py           # Authentication and JWT
│   ├── routes.py         # API endpoints
│   ├── risk_engine.py    # Risk evaluation logic
│   └── analytics.py      # Analytics engine
├── run.py               # Entry point
└── requirements.txt     # Dependencies
```

## Security

- Passwords are hashed using werkzeug.security
- JWT tokens for stateless authentication
- Role-based access control on endpoints
- CORS enabled for frontend communication

## License

MIT
