# MediSense Quick Start Guide

## Prerequisites
- Python 3.8+
- Node.js 18+ (for frontend)
- pip and npm

## Quick Setup (5 minutes)

### 1. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
npm install
```

### 3. Initialize Database
```bash
cd backend
python init_db.py
cd ..
```

### 4. Start Backend
```bash
cd backend
python run.py
```
Backend runs on: http://localhost:5000

### 5. Start Frontend (in another terminal)
```bash
npm run dev
```
Frontend runs on: http://localhost:3000

## Sample Credentials

After running `python init_db.py`, you can use these test accounts:

**Individual User:**
- Email: `john@example.com`
- Password: `password123`

**Doctor User:**
- Email: `doctor@example.com`
- Password: `password123`

## Quick API Test

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"password123"}'
```

### Record Health Metric
```bash
curl -X POST http://localhost:5000/api/health-metrics \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "systolic_bp": 130,
    "diastolic_bp": 85,
    "weight": 75.5,
    "heart_rate": 72
  }'
```

### Get Your Metrics
```bash
curl -X GET http://localhost:5000/api/health-metrics \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Run Tests

### Unit Tests
```bash
cd backend
python -m unittest tests.test_risk_engine -v
cd ..
```

### API Integration Tests
```bash
cd backend
python test_api.py
cd ..
```

## Docker Deployment

```bash
docker-compose up -d
```

- Backend: http://localhost:5000
- Frontend: http://localhost:3000

## Project Structure

```
medisense/
├── backend/                 # Python Flask backend
│   ├── app/
│   │   ├── models.py       # Database models
│   │   ├── auth.py         # Authentication
│   │   ├── routes.py       # API endpoints
│   │   ├── risk_engine.py  # Risk evaluation
│   │   └── analytics.py    # Analytics
│   ├── run.py              # Flask entry point
│   ├── init_db.py          # Database setup
│   └── test_api.py         # API tests
├── app/                     # Next.js frontend
├── requirements.txt         # Python dependencies
└── package.json            # Node dependencies
```

## Key Features

### Health Tracking
- Record blood pressure, weight, heart rate
- View historical trends
- Automatic risk assessment

### Risk Evaluation
- Rule-based clinical assessment
- Blood pressure thresholds (WHO/AHA)
- Age-adjusted risk scoring
- Trend analysis

### Doctor Dashboard
- View all patients
- Population analytics
- Individual patient summaries
- Risk distribution

## API Documentation

Complete API documentation: [backend/API_DOCUMENTATION.md](./backend/API_DOCUMENTATION.md)

## Development Guides

- [Full Development Guide](./DEVELOPMENT.md)
- [Backend README](./backend/README.md)
- [Error Fixes Summary](./ERROR_FIXES_SUMMARY.md)

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### Database Issues
```bash
# Reset database
cd backend
rm medisense.db
python init_db.py
```

### Module Import Errors
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Support

- See [DEVELOPMENT.md](./DEVELOPMENT.md) for detailed information
- See [VERIFICATION_CHECKLIST.md](./VERIFICATION_CHECKLIST.md) for test results
- Check [ERROR_FIXES_SUMMARY.md](./ERROR_FIXES_SUMMARY.md) for recent fixes

## Next Steps

1. Explore the API: [http://localhost:5000/api/auth/login](http://localhost:5000/api/auth/login)
2. Build frontend components for dashboard
3. Implement visualization with health trend charts
4. Add AI-powered health explanations
5. Deploy to production

Happy coding! 🚀
