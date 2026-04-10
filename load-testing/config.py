import os

# Load testing configuration
TARGET_URL = os.getenv("TARGET_URL", "http://localhost")

# Test scenarios
TEST_SCENARIOS = {
    "small": {
        "subjects_count": 20,
        "teachers_count": 10,
        "rooms_count": 8,
        "students_count": 50,
        "description": "Small scale test (20 subjects)"
    },
    "medium": {
        "subjects_count": 50,
        "teachers_count": 20,
        "rooms_count": 15,
        "students_count": 100,
        "description": "Medium scale test (50 subjects)"
    },
    "large": {
        "subjects_count": 100,
        "teachers_count": 40,
        "rooms_count": 25,
        "students_count": 200,
        "description": "Large scale test (100 subjects)"
    }
}

# Default test credentials
DEFAULT_CREDENTIALS = {
    "admin": {
        "username": "admin",
        "password": "admin123"
    },
    "faculty": {
        "username": "faculty1", 
        "password": "faculty123"
    },
    "student": {
        "username": "student1",
        "password": "student123"
    }
}

# Load testing parameters
LOAD_TEST_PARAMS = {
    "users": 50,
    "spawn_rate": 5,
    "run_time": "5m",
    "host": TARGET_URL
}
