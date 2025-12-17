# MediSense API Documentation

## Authentication

All protected endpoints require a JWT token in the `Authorization` header:

```
Authorization: Bearer <token>
```

## Endpoints

### 1. Authentication

#### Register User
```
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "first_name": "John",
  "last_name": "Doe",
  "role": "individual",  // or "doctor"
  "date_of_birth": "1990-05-15"  // Optional, for individuals
}

Response (201):
{
  "message": "User created successfully",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-05-15",
    "role": "individual",
    "created_at": "2024-01-15T10:00:00"
  },
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Login
```
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response (200):
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-05-15",
    "role": "individual",
    "created_at": "2024-01-15T10:00:00"
  },
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Get Current User
```
GET /api/auth/me
Authorization: Bearer <token>

Response (200):
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-05-15",
  "role": "individual",
  "created_at": "2024-01-15T10:00:00"
}
```

### 2. Health Metrics (Individual Users)

#### Record Health Metric
```
POST /api/health-metrics
Authorization: Bearer <token>
Content-Type: application/json

{
  "systolic_bp": 130,
  "diastolic_bp": 85,
  "weight": 75.5,
  "heart_rate": 72,
  "notes": "Feeling tired today",
  "recorded_at": "2024-01-15T10:30:00"  // Optional, defaults to current time
}

Response (201):
{
  "message": "Health metric recorded",
  "metric": {
    "id": 1,
    "user_id": 1,
    "systolic_bp": 130,
    "diastolic_bp": 85,
    "weight": 75.5,
    "heart_rate": 72,
    "notes": "Feeling tired today",
    "recorded_at": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00"
  },
  "assessment": {
    "id": 1,
    "health_metric_id": 1,
    "risk_level": "moderate",
    "risk_score": 45.5,
    "factors": {
      "age": 33,
      "bp_score": 20,
      "age_weight": 1.0,
      "trend_score": 0,
      "systolic_bp": 130,
      "diastolic_bp": 85
    },
    "created_at": "2024-01-15T10:30:00"
  }
}
```

#### Get Health Metrics
```
GET /api/health-metrics
Authorization: Bearer <token>

For individual users: Returns their own metrics
For doctors: Requires ?user_id=<id> parameter

Response (200):
[
  {
    "id": 1,
    "user_id": 1,
    "systolic_bp": 130,
    "diastolic_bp": 85,
    "weight": 75.5,
    "heart_rate": 72,
    "notes": "Feeling tired today",
    "recorded_at": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00"
  },
  ...
]
```

#### Get Specific Health Metric
```
GET /api/health-metrics/<id>
Authorization: Bearer <token>

Response (200):
{
  "metric": {
    "id": 1,
    "user_id": 1,
    "systolic_bp": 130,
    "diastolic_bp": 85,
    "weight": 75.5,
    "heart_rate": 72,
    "notes": "Feeling tired today",
    "recorded_at": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00"
  },
  "assessment": {
    "id": 1,
    "health_metric_id": 1,
    "risk_level": "moderate",
    "risk_score": 45.5,
    "factors": {...},
    "created_at": "2024-01-15T10:30:00"
  }
}
```

#### Delete Health Metric
```
DELETE /api/health-metrics/<id>
Authorization: Bearer <token>

Response (200):
{
  "message": "Metric deleted"
}
```

### 3. Risk Assessment

#### Get Risk Assessments
```
GET /api/risk-assessments
Authorization: Bearer <token>

For individual users: Returns their risk assessments
For doctors: Requires ?user_id=<id> parameter

Response (200):
[
  {
    "id": 1,
    "health_metric_id": 1,
    "risk_level": "moderate",
    "risk_score": 45.5,
    "factors": {
      "age": 33,
      "bp_score": 20,
      "age_weight": 1.0,
      "trend_score": 0,
      "systolic_bp": 130,
      "diastolic_bp": 85
    },
    "created_at": "2024-01-15T10:30:00"
  },
  ...
]
```

### 4. Doctor Dashboard

#### Get Population Analytics
```
GET /api/analytics/dashboard
Authorization: Bearer <token>
Role: doctor

Response (200):
{
  "total_patients": 150,
  "total_metrics_recorded": 1250,
  "recent_metrics_count": 45,
  "risk_distribution": {
    "low": 89,
    "moderate": 45,
    "high": 16
  },
  "average_systolic_bp": 128.5,
  "average_diastolic_bp": 82.3,
  "average_heart_rate": 71.2,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Get Patient Summary
```
GET /api/analytics/patient-summary/<user_id>
Authorization: Bearer <token>
Role: doctor

Response (200):
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-05-15",
    "role": "individual",
    "created_at": "2024-01-15T10:00:00"
  },
  "metrics_count": 25,
  "latest_metric": {
    "id": 25,
    "user_id": 1,
    "systolic_bp": 132,
    "diastolic_bp": 86,
    "weight": 76.2,
    "heart_rate": 73,
    "notes": null,
    "recorded_at": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00"
  },
  "latest_assessment": {
    "id": 25,
    "health_metric_id": 25,
    "risk_level": "moderate",
    "risk_score": 48.2,
    "factors": {...},
    "created_at": "2024-01-15T10:30:00"
  },
  "trend": {
    "systolic_bp_change": 2,
    "systolic_bp_trend": "increasing",
    "weight_change": 0.7,
    "weight_trend": "increasing",
    "heart_rate_change": 1,
    "diastolic_bp_change": 1
  },
  "metrics_by_month": {
    "2024-01": [...],
    "2023-12": [...],
    ...
  }
}
```

#### Get All Users (Patient List)
```
GET /api/users
Authorization: Bearer <token>
Role: doctor

Response (200):
[
  {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_of_birth": "1990-05-15",
    "role": "individual",
    "created_at": "2024-01-15T10:00:00",
    "latest_metric": {
      "id": 25,
      "user_id": 1,
      "systolic_bp": 132,
      "diastolic_bp": 86,
      "weight": 76.2,
      "heart_rate": 73,
      "notes": null,
      "recorded_at": "2024-01-15T10:30:00",
      "created_at": "2024-01-15T10:30:00"
    },
    "latest_assessment": {
      "id": 25,
      "health_metric_id": 25,
      "risk_level": "moderate",
      "risk_score": 48.2,
      "factors": {...},
      "created_at": "2024-01-15T10:30:00"
    }
  },
  ...
]
```

### 5. Health Check

#### Health Check
```
GET /api/health/error

Response (200):
{
  "status": "ok"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "message": "Missing required fields"
}
```

### 401 Unauthorized
```json
{
  "message": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "message": "Insufficient permissions"
}
```

### 404 Not Found
```json
{
  "message": "Metric not found"
}
```

### 409 Conflict
```json
{
  "message": "Email already exists"
}
```

## Risk Assessment Details

### Risk Score Calculation

1. **Blood Pressure Score** (0-50 points)
   - Normal (<120/<80): 0 points
   - Elevated (120-129/<80): 10 points
   - Stage 1 (130-139/80-89): 20 points
   - Stage 2 (140+/90+): 35 points
   - Crisis (180+/120+): 50 points

2. **Age-Based Weight** (0.8x - 1.4x)
   - <18: 0.8x
   - 18-30: 0.9x
   - 30-40: 1.0x
   - 40-50: 1.1x
   - 50-60: 1.2x
   - 60-70: 1.3x
   - 70+: 1.4x

3. **Trend Score** (0-20 points)
   - Based on 90-day trend analysis
   - Worsening BP increases score
   - Weight increase by >5kg increases score

### Risk Levels
- **Low Risk**: Total score < 30
- **Moderate Risk**: Total score 30-60
- **High Risk**: Total score > 60

## Authentication Flow

1. User registers or logs in
2. Server returns JWT token
3. Client includes token in Authorization header
4. Server validates token for each request
5. Token expires after 24 hours

## Rate Limiting

Currently not implemented but recommended for production.

## CORS

CORS is enabled for all origins. Update CORS configuration in production.
