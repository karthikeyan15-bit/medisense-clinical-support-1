#!/usr/bin/env python
"""Quick API test script."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, User, HealthMetric


def test_api():
    """Test basic API functionality."""
    app = create_app('testing')
    client = app.test_client()

    print("\n=== MediSense API Test ===\n")

    # Test 1: Register user
    print("Test 1: Register user...")
    response = client.post('/api/auth/register', json={
        'email': 'testuser@example.com',
        'password': 'testpass123',
        'first_name': 'Test',
        'last_name': 'User',
    })
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    data = response.get_json()
    token = data['token']
    user_id = data['user']['id']
    print(f"✓ User registered with ID: {user_id}")

    # Test 2: Login
    print("\nTest 2: Login...")
    response = client.post('/api/auth/login', json={
        'email': 'testuser@example.com',
        'password': 'testpass123',
    })
    assert response.status_code == 200
    print("✓ Login successful")

    # Test 3: Get current user
    print("\nTest 3: Get current user...")
    response = client.get('/api/auth/me', headers={
        'Authorization': f'Bearer {token}'
    })
    assert response.status_code == 200
    user = response.get_json()
    assert user['email'] == 'testuser@example.com'
    print(f"✓ Retrieved user: {user['first_name']} {user['last_name']}")

    # Test 4: Record health metric
    print("\nTest 4: Record health metric...")
    response = client.post('/api/health-metrics', 
        headers={'Authorization': f'Bearer {token}'},
        json={
            'systolic_bp': 130,
            'diastolic_bp': 85,
            'weight': 75.5,
            'heart_rate': 72,
            'notes': 'Test metric',
        }
    )
    assert response.status_code == 201
    metric_data = response.get_json()
    metric_id = metric_data['metric']['id']
    risk_level = metric_data['assessment']['risk_level']
    risk_score = metric_data['assessment']['risk_score']
    print(f"✓ Health metric recorded (ID: {metric_id})")
    print(f"  Risk Level: {risk_level}, Score: {risk_score:.1f}")

    # Test 5: Get health metrics
    print("\nTest 5: Get health metrics...")
    response = client.get('/api/health-metrics',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200
    metrics = response.get_json()
    print(f"✓ Retrieved {len(metrics)} health metric(s)")

    # Test 6: Get risk assessments
    print("\nTest 6: Get risk assessments...")
    response = client.get('/api/risk-assessments',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200
    assessments = response.get_json()
    print(f"✓ Retrieved {len(assessments)} risk assessment(s)")

    # Test 7: Delete health metric
    print("\nTest 7: Delete health metric...")
    response = client.delete(f'/api/health-metrics/{metric_id}',
        headers={'Authorization': f'Bearer {token}'}
    )
    assert response.status_code == 200
    print("✓ Health metric deleted")

    # Test 8: Health check
    print("\nTest 8: Health check...")
    response = client.get('/api/health/error')
    assert response.status_code == 200
    print("✓ Health check passed")

    print("\n=== All Tests Passed! ===\n")


if __name__ == '__main__':
    test_api()
