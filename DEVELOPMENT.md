# MediSense Development Guide

This guide covers development setup, architecture, and best practices for contributing to MediSense.

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Project Architecture](#project-architecture)
3. [Backend Development](#backend-development)
4. [Frontend Development](#frontend-development)
5. [Testing](#testing)
6. [Database Management](#database-management)
7. [API Development](#api-development)
8. [Best Practices](#best-practices)

## Development Environment Setup

### Prerequisites

- Python 3.8+ (backend)
- Node.js 18+ (frontend)
- Git
- PostgreSQL or SQLite (database)

### Quick Start

#### 1. Clone Repository

```bash
git clone <repository-url>
cd medisense
```

#### 2. Backend Setup

```bash
cd backend

pip install -r ../requirements.txt

cp .env.example .env

python init_db.py

python run.py
```

Backend runs on `http://localhost:5000`

#### 3. Frontend Setup

```bash
npm install

npm run dev
```

Frontend runs on `http://localhost:3000`

### Using Docker

For complete isolation using Docker:

```bash
docker-compose up -d
```

This starts both backend (port 5000) and frontend (port 3000).

## Project Architecture

### Backend Architecture

```
backend/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # SQLAlchemy models (User, HealthMetric, etc.)
│   ├── auth.py              # JWT authentication and decorators
│   ├── routes.py            # API endpoints
│   ├── risk_engine.py       # Rule-based risk evaluation
│   └── analytics.py         # Analytics computation
├── config.py                # Configuration management
├── run.py                   # Entry point
├── init_db.py              # Database initialization
└── requirements.txt         # Python dependencies
```

### Frontend Architecture

```
app/
├── page.tsx                # Main page component
├── layout.tsx              # Layout wrapper
├── globals.css             # Global styles
└── favicon.ico             # Favicon
```

### Database Schema

**Users**
- id (PK)
- email (unique)
- password_hash
- first_name, last_name
- date_of_birth
- role (individual | doctor)
- created_at, updated_at

**HealthMetrics**
- id (PK)
- user_id (FK)
- systolic_bp, diastolic_bp
- weight
- heart_rate
- notes
- recorded_at
- created_at, updated_at

**RiskAssessments**
- id (PK)
- health_metric_id (FK)
- risk_level (low | moderate | high)
- risk_score (0-100)
- factors (JSON)
- created_at

**HealthReports**
- id (PK)
- user_id (FK)
- report_type
- summary
- file_path
- created_at

## Backend Development

### Adding New Endpoints

1. Add route to `backend/app/routes.py`
2. Use decorators for authentication/authorization:

```python
@bp.route('/new-endpoint', methods=['POST'])
@token_required
@role_required('individual')
def new_endpoint():
    data = request.get_json()
    # Implementation
    return jsonify({'message': 'success'}), 200
```

### Modifying Models

1. Edit model in `backend/app/models.py`
2. Database changes:
   - SQLite: Auto-created on app startup
   - PostgreSQL: Manual migration required

### Working with Risk Engine

The risk engine is in `backend/app/risk_engine.py`:

```python
assessment = RiskEvaluationEngine.calculate_risk(user, health_metric)
# Returns: {'risk_level': 'moderate', 'risk_score': 45.5, 'factors': {...}}
```

Risk factors:
- Blood pressure assessment (0-50 points)
- Age weighting (0.8x - 1.4x multiplier)
- Trend analysis (0-20 points from 90-day history)

### Environment Variables

Create `.env` in backend directory:

```
FLASK_ENV=development
FLASK_APP=run.py
DATABASE_URL=sqlite:///medisense.db
SECRET_KEY=dev-secret-key
OPENAI_API_KEY=your-key-here
```

## Frontend Development

### Component Structure

Components use React with TypeScript:

```typescript
interface Props {
  prop1: string;
  prop2: number;
}

export default function Component({ prop1, prop2 }: Props) {
  return <div>{prop1}</div>;
}
```

### API Communication

Frontend should communicate with backend via `/api/*` endpoints.

Example fetch in Next.js:

```typescript
const response = await fetch('http://localhost:5000/api/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'password123',
  }),
});

const data = await response.json();
const token = data.token;

localStorage.setItem('token', token);
```

### Styling

Project uses Tailwind CSS. Update styles in component files.

## Testing

### Backend Tests

Run Python tests:

```bash
cd backend
python -m pytest tests/
```

Test files are in `backend/tests/`:
- `test_risk_engine.py` - Risk evaluation tests

Add new tests following existing patterns.

### Frontend Tests

Setup jest/testing-library as needed:

```bash
npm test
```

## Database Management

### Initialize Database

```bash
cd backend
python init_db.py
```

Creates tables and sample data (dev only).

### Reset Database

SQLite:
```bash
rm backend/medisense.db
python backend/init_db.py
```

PostgreSQL:
```bash
dropdb medisense
createdb medisense
python backend/init_db.py
```

### Querying Database

Direct SQLite query:

```bash
cd backend
sqlite3 medisense.db

sqlite> SELECT * FROM users;
sqlite> .quit
```

## API Development

### Request/Response Pattern

All responses follow this pattern:

```json
{
  "message": "descriptive message",
  "data": {},
  "status": "success"
}
```

Error responses:

```json
{
  "message": "error description",
  "status": "error"
}
```

### Adding New Endpoints

1. Design endpoint:
   - URL: `/api/resource` or `/api/resource/<id>`
   - Method: GET, POST, PUT, DELETE
   - Auth: token_required, role_required

2. Implement in `routes.py`

3. Document in `API_DOCUMENTATION.md`

4. Test with cURL:

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass"}'
```

## Best Practices

### Code Style

**Python**
- Follow PEP 8
- Use type hints where possible
- Document functions with docstrings

**JavaScript/TypeScript**
- Follow ESLint config
- Use type annotations
- Name components clearly

### Git Workflow

```bash
git checkout -b feature/feature-name
git add .
git commit -m "Add feature description"
git push origin feature/feature-name
# Create pull request
```

### Error Handling

**Backend**

```python
try:
    # operation
except SpecificException as e:
    return jsonify({'message': str(e)}), 400
```

**Frontend**

```typescript
try {
  const response = await fetch('/api/endpoint');
  if (!response.ok) throw new Error('API error');
  return await response.json();
} catch (error) {
  console.error(error);
}
```

### Security

- Never commit secrets
- Use environment variables
- Hash passwords (already implemented)
- Validate all inputs
- Use HTTPS in production
- Implement rate limiting

### Performance

- Use database indexes for frequently queried fields
- Cache computed analytics
- Paginate list endpoints
- Compress API responses
- Optimize database queries

### Documentation

- Keep README.md updated
- Document API changes in API_DOCUMENTATION.md
- Add docstrings to functions
- Comment complex logic

## Debugging

### Backend Debugging

Flask debug mode is on in development:

```python
app.run(debug=True)
```

Use logging:

```python
import logging
logging.debug('debug message')
logging.error('error message')
```

### Frontend Debugging

Use browser DevTools:
- Inspect network requests
- Check local storage for tokens
- Console for JavaScript errors

Check Next.js logs in terminal.

## Deployment

### Environment Variables for Production

```
FLASK_ENV=production
DATABASE_URL=postgresql://user:pass@host/medisense
SECRET_KEY=very-secret-key
```

### Production Checklist

- [ ] Update SECRET_KEY
- [ ] Set DATABASE_URL
- [ ] Enable HTTPS
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Set up monitoring/alerts
- [ ] Run security audit
- [ ] Test error handling

## Troubleshooting

### Port Already in Use

```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### Database Errors

- Check DATABASE_URL
- Ensure database server is running
- Run migrations if needed

### CORS Issues

CORS is enabled for all origins in development. Update in production:

```python
CORS(app, resources={r"/api/*": {"origins": ["https://yourdomain.com"]}})
```

### Module Import Errors

Ensure working directory is correct:

```bash
cd backend
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python run.py
```

## Contributing

1. Fork repository
2. Create feature branch
3. Make changes
4. Write tests
5. Update documentation
6. Submit pull request

## Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)

## Questions?

Check existing documentation or create an issue.
