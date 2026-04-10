# API Documentation for Distributed Timetable Generator

## Overview

The Distributed Timetable Generator provides RESTful APIs for authentication, timetable generation, and analytics. All APIs use JSON for request/response format and implement JWT-based authentication.

## Base URLs

- **Development**: `http://127.0.0.1:9990` (Auth), `http://127.0.0.1:9991` (Timetable), `http://127.0.0.1:9992` (Analytics)
- **Staging**: `https://staging-api.timetable-generator.com`
- **Production**: `https://api.timetable-generator.com`

## Authentication

All API endpoints (except login) require JWT authentication. Include the token in the Authorization header:

```
Authorization: Bearer <jwt_token>
```

## Authentication Service API (Port 9990)

### POST /login
Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "admin-001",
    "username": "admin",
    "email": "admin@timetable.com",
    "full_name": "System Administrator",
    "role": "admin"
  }
}
```

**Status Codes:**
- `200`: Authentication successful
- `401`: Invalid credentials
- `400`: Bad request format

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "auth-service",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### GET /
Service information endpoint.

**Response:**
```json
{
  "message": "Auth Service running",
  "port": 9990,
  "version": "1.0.0"
}
```

## Timetable Service API (Port 9991)

### POST /generate
Generate a new timetable with AI optimization.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request Body:**
```json
{
  "subjects_count": 20,
  "teachers_count": 10,
  "rooms_count": 8,
  "students_count": 50
}
```

**Response:**
```json
{
  "success": true,
  "timetable": {
    "id": "tt-12345",
    "name": "Generated Timetable 2024-01-01 12:00",
    "config": {
      "subjects_count": 20,
      "teachers_count": 10,
      "rooms_count": 8,
      "students_count": 50
    },
    "scheduled_classes": [
      {
        "id": "class-001",
        "subject_id": "SUB001",
        "teacher_id": "TEA001",
        "room_id": "ROOM001",
        "student_group_ids": ["STU001", "STU002"],
        "day": "Monday",
        "start_time": "08:00",
        "end_time": "09:00"
      }
    ],
    "created_at": "2024-01-01T12:00:00Z",
    "updated_at": "2024-01-01T12:00:00Z"
  },
  "message": "Timetable generated successfully",
  "generation_time_ms": 1250
}
```

**Status Codes:**
- `200`: Timetable generated successfully
- `401`: Authentication required
- `403`: Insufficient permissions
- `400`: Invalid input parameters
- `500`: Internal server error

### GET /timetables
Retrieve all generated timetables.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
[
  {
    "id": "tt-12345",
    "name": "Generated Timetable 2024-01-01 12:00",
    "config": {
      "subjects_count": 20,
      "teachers_count": 10,
      "rooms_count": 8,
      "students_count": 50
    },
    "created_at": "2024-01-01T12:00:00Z",
    "updated_at": "2024-01-01T12:00:00Z",
    "scheduled_classes": []
  }
]
```

### GET /timetables/{timetable_id}
Retrieve a specific timetable.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "id": "tt-12345",
  "name": "Generated Timetable 2024-01-01 12:00",
  "config": {
    "subjects_count": 20,
    "teachers_count": 10,
    "rooms_count": 8,
    "students_count": 50
  },
  "scheduled_classes": [
    {
      "id": "class-001",
      "subject_id": "SUB001",
      "teacher_id": "TEA001",
      "room_id": "ROOM001",
      "student_group_ids": ["STU001", "STU002"],
      "day": "Monday",
      "start_time": "08:00",
      "end_time": "09:00"
    }
  ],
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "timetable-service",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Analytics Service API (Port 9992)

### GET /workload/{timetable_id}
Analyze teacher workload for a specific timetable.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "teacher_workloads": [
    {
      "teacher_id": "TEA001",
      "teacher_name": "John Smith",
      "total_hours": 20,
      "workload_percentage": 80.0,
      "subjects": ["Math", "Physics"],
      "classes": [
        {
          "subject_id": "SUB001",
          "day": "Monday",
          "start_time": "08:00",
          "end_time": "09:00",
          "room_id": "ROOM001"
        }
      ]
    }
  ],
  "chart_data": {
    "labels": ["John Smith", "Jane Doe"],
    "datasets": [
      {
        "label": "Teaching Hours",
        "data": [20, 18],
        "backgroundColor": ["#3C3489", "#D85A30"],
        "borderColor": ["#3C3489", "#D85A30"],
        "borderWidth": 2
      }
    ]
  },
  "total_teaching_hours": 38,
  "average_workload": 19.0,
  "max_workload": 20,
  "min_workload": 18
}
```

### GET /room-utilization/{timetable_id}
Analyze room utilization for a specific timetable.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "room_utilizations": [
    {
      "room_id": "ROOM001",
      "room_name": "Room 101",
      "total_hours": 40,
      "utilization_percentage": 83.3,
      "capacity": 30,
      "classes": [
        {
          "subject_id": "SUB001",
          "day": "Monday",
          "start_time": "08:00",
          "end_time": "09:00",
          "students_count": 25
        }
      ]
    }
  ],
  "chart_data": {
    "labels": ["Room 101", "Room 102"],
    "datasets": [
      {
        "label": "Utilization %",
        "data": [83.3, 75.0],
        "backgroundColor": ["#D85A30", "#3C3489"],
        "borderColor": ["#D85A30", "#3C3489"],
        "borderWidth": 2
      }
    ]
  },
  "total_room_hours": 80,
  "average_utilization": 79.2,
  "max_utilization": 83.3,
  "min_utilization": 75.0
}
```

### GET /statistics/{timetable_id}
Get comprehensive statistics for a timetable.

**Request Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "overview": {
    "total_classes": 100,
    "total_teachers": 10,
    "total_rooms": 8,
    "total_students": 50,
    "generation_time_ms": 1250
  },
  "conflicts_resolved": 5,
  "optimization_score": 0.95,
  "efficiency_metrics": {
    "room_efficiency": 0.85,
    "teacher_efficiency": 0.90,
    "time_slot_efficiency": 0.88
  },
  "distribution": {
    "subjects_per_day": {
      "Monday": 20,
      "Tuesday": 20,
      "Wednesday": 20,
      "Thursday": 20,
      "Friday": 20
    },
    "time_slots": {
      "08:00-09:00": 20,
      "09:00-10:00": 20,
      "10:00-11:00": 20,
      "11:00-12:00": 20,
      "13:00-14:00": 20
    }
  }
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "analytics-service",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Error Handling

### Standard Error Response Format
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field": "Additional error details"
    }
  }
}
```

### Common Error Codes

#### Authentication Errors
- `AUTH_001`: Invalid credentials
- `AUTH_002`: Token expired
- `AUTH_003`: Invalid token
- `AUTH_004`: Insufficient permissions

#### Validation Errors
- `VALIDATION_001`: Invalid input parameters
- `VALIDATION_002`: Missing required fields
- `VALIDATION_003`: Invalid data format

#### Business Logic Errors
- `BUSINESS_001`: Timetable generation failed
- `BUSINESS_002`: Resource not found
- `BUSINESS_003`: Conflict detected

#### System Errors
- `SYSTEM_001`: Internal server error
- `SYSTEM_002`: Database connection error
- `SYSTEM_003`: Service unavailable

## Rate Limiting

API endpoints are rate-limited to prevent abuse:

- **Authentication**: 10 requests per minute
- **Timetable Generation**: 5 requests per minute
- **Analytics**: 20 requests per minute

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 8
X-RateLimit-Reset: 1640995200
```

## Pagination

Endpoints that return lists support pagination:

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `sort`: Sort field
- `order`: Sort order (asc/desc)

**Response:**
```json
{
  "items": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 100,
    "pages": 5
  }
}
```

## Data Models

### User Model
```json
{
  "id": "user-001",
  "username": "admin",
  "email": "admin@timetable.com",
  "full_name": "System Administrator",
  "role": "admin|faculty|student",
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Timetable Model
```json
{
  "id": "tt-001",
  "name": "Generated Timetable 2024-01-01",
  "config": {
    "subjects_count": 20,
    "teachers_count": 10,
    "rooms_count": 8,
    "students_count": 50
  },
  "scheduled_classes": [...],
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Scheduled Class Model
```json
{
  "id": "class-001",
  "subject_id": "SUB001",
  "teacher_id": "TEA001",
  "room_id": "ROOM001",
  "student_group_ids": ["STU001", "STU002"],
  "day": "Monday|Tuesday|Wednesday|Thursday|Friday",
  "start_time": "08:00",
  "end_time": "09:00",
  "created_at": "2024-01-01T12:00:00Z"
}
```

## SDK and Client Libraries

### Python SDK Example
```python
from timetable_client import TimetableClient

# Initialize client
client = TimetableClient(base_url="http://127.0.0.1:9990")

# Authenticate
token = client.auth.login("admin", "admin")

# Generate timetable
timetable = client.timetable.generate(
    subjects_count=20,
    teachers_count=10,
    rooms_count=8,
    students_count=50
)

# Get analytics
workload = client.analytics.get_workload(timetable.id)
```

### JavaScript SDK Example
```javascript
import { TimetableClient } from 'timetable-client-js';

// Initialize client
const client = new TimetableClient('http://127.0.0.1:9990');

// Authenticate
const token = await client.auth.login('admin', 'admin');

// Generate timetable
const timetable = await client.timetable.generate({
  subjects_count: 20,
  teachers_count: 10,
  rooms_count: 8,
  students_count: 50
});

// Get analytics
const workload = await client.analytics.getWorkload(timetable.id);
```

## Testing

### Testing Endpoints
Use the provided test endpoints for development:

```bash
# Health checks
curl http://127.0.0.1:9990/health
curl http://127.0.0.1:9991/health
curl http://127.0.0.1:9992/health

# Authentication
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin"}' \
  http://127.0.0.1:9990/login

# Timetable generation
curl -X POST -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"subjects_count":10,"teachers_count":5,"rooms_count":3,"students_count":30}' \
  http://127.0.0.1:9991/generate
```

## Versioning

API versioning follows semantic versioning:
- **v1.0.0**: Current stable version
- **v1.1.0**: Upcoming features
- **v2.0.0**: Major breaking changes

Version is specified in the URL path:
```
https://api.timetable-generator.com/v1/timetables
```

## Support

### Documentation
- **Swagger UI**: Available at `/docs` endpoint for each service
- **Architecture Guide**: `docs/ARCHITECTURE.md`
- **Deployment Guide**: `docs/DEPLOYMENT.md`

### Getting Help
- **Issues**: Create GitHub issues for bugs
- **Questions**: Contact development team
- **API Status**: Check `/health` endpoints
