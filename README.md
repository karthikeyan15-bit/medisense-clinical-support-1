# MediSense - Intelligent Health Monitoring & Clinical Decision Support System

A comprehensive Python-based healthcare platform designed to enable individuals to track their health metrics and provide healthcare professionals with population-level analytics and insights.

## System Overview

MediSense is a full-stack health monitoring system built with:
- **Backend**: Python Flask with SQLAlchemy ORM
- **Frontend**: Next.js with React and TypeScript
- **Database**: SQLite (development) / PostgreSQL (production)

### Key Features

- **Individual Health Tracking**: Record and monitor personal health metrics over time
- **Rule-Based Risk Assessment**: Evaluate health status using clinical thresholds
- **Population Analytics**: Help healthcare providers understand population health trends
- **Role-Based Access**: Secure separation between patient and provider access
- **Health Trend Analysis**: Visualize health metrics and trends over time
- **Clinical Decision Support**: Data-driven insights without replacing professional judgment

## Project Structure

```
MediSense/
├── frontend/                    # Next.js application
│   ├── app/                    # Next.js app directory
│   ├── components/             # React components
│   ├── package.json
│   └── tsconfig.json
│
├── backend/                    # Python Flask backend
│   ├── app/
│   │   ├── __init__.py         # Flask app factory
│   │   ├── models.py           # Database models
│   │   ├── auth.py             # Authentication logic
│   │   ├── routes.py           # API endpoints
│   │   ├── risk_engine.py      # Risk evaluation
│   │   └── analytics.py        # Analytics engine
│   ├── run.py                  # Flask entry point
│   ├── requirements.txt
│   └── README.md
│
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- pip

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r ../requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Run the Flask development server:
```bash
python run.py
```

The backend API will be available at `http://localhost:5000`.

### Frontend Setup

1. Install JavaScript dependencies:
```bash
npm install
```

2. Run the Next.js development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and receive JWT token
- `GET /api/auth/me` - Get current user profile

### Health Metrics (Individual Users)
- `POST /api/health-metrics` - Record health metric
- `GET /api/health-metrics` - List user's metrics
- `GET /api/health-metrics/<id>` - Get metric with risk assessment
- `DELETE /api/health-metrics/<id>` - Delete metric

### Risk Assessment
- `GET /api/risk-assessments` - Get user's risk assessments

### Doctor Dashboard
- `GET /api/analytics/dashboard` - Population analytics
- `GET /api/analytics/patient-summary/<user_id>` - Patient summary
- `GET /api/users` - List all patients

## Health Metrics

The system tracks the following health metrics:

- **Blood Pressure**: Systolic and diastolic readings
- **Weight**: In kilograms
- **Heart Rate**: Beats per minute

Each metric is recorded with a timestamp and optional notes.

## Risk Evaluation

The risk engine evaluates health metrics using rule-based logic:

### Risk Factors
1. **Blood Pressure Assessment** (WHO/AHA guidelines)
   - Normal: <120/<80 mmHg
   - Elevated: 120-129/<80 mmHg
   - Stage 1: 130-139/80-89 mmHg
   - Stage 2: ≥140/≥90 mmHg

2. **Age-Based Weighting**
   - Risk adjusts based on age (0.8x for <18 to 1.4x for 70+)

3. **Trend Analysis**
   - Evaluates changes over 90-day period
   - Detects worsening trends

### Risk Levels
- **Low Risk**: Score < 30
- **Moderate Risk**: Score 30-60
- **High Risk**: Score > 60

## Database Schema

### Users Table
- id, email, password_hash, first_name, last_name, date_of_birth, role, created_at, updated_at

### Health Metrics Table
- id, user_id, systolic_bp, diastolic_bp, weight, heart_rate, notes, recorded_at, created_at, updated_at

### Risk Assessments Table
- id, health_metric_id, risk_level, risk_score, factors (JSON), created_at

### Health Reports Table
- id, user_id, report_type, summary, file_path, created_at

## Security

- Passwords hashed with werkzeug.security
- JWT token-based authentication
- Role-based access control (RBAC)
- CORS enabled for frontend-backend communication
- SQL injection protection via SQLAlchemy ORM

## Development

### Running Tests

Backend tests:
```bash
cd backend
python -m pytest
```

Frontend tests:
```bash
npm test
```

### Code Style

- **Python**: Follow PEP 8 guidelines
- **JavaScript/TypeScript**: Use ESLint configuration

## Deployment

### Production Configuration

Update `backend/app/__init__.py` with production database URI and secret key.

Environment variables to set:
- `FLASK_ENV=production`
- `DATABASE_URL=postgresql://...`
- `SECRET_KEY=your-secret-key`
- `OPENAI_API_KEY=your-api-key` (optional, for LLM features)

## Future Enhancements

- AI-powered health explanations using LLMs
- PDF report generation
- Medication tracking
- Appointment scheduling
- Doctor-patient messaging
- Mobile application

## License

MIT

## Support

For documentation and API details, see:
- [Backend README](./backend/README.md)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Next.js Documentation](https://nextjs.org/docs)
