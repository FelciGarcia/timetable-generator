#!/usr/bin/env python3
"""
Smoke tests for Distributed Timetable Generator
"""

import os
import sys
import requests
import time
import argparse
from typing import Dict, List

class SmokeTests:
    def __init__(self, environment: str = "staging"):
        self.environment = environment
        self.base_urls = {
            "staging": {
                "auth": "https://staging-api.timetable-generator.com",
                "timetable": "https://staging-api.timetable-generator.com",
                "analytics": "https://staging-api.timetable-generator.com",
                "frontend": "https://staging.timetable-generator.com"
            },
            "production": {
                "auth": "https://api.timetable-generator.com",
                "timetable": "https://api.timetable-generator.com",
                "analytics": "https://api.timetable-generator.com",
                "frontend": "https://timetable-generator.com"
            },
            "local": {
                "auth": "http://127.0.0.1:9990",
                "timetable": "http://127.0.0.1:9991",
                "analytics": "http://127.0.0.1:9992",
                "frontend": "http://localhost:3000"
            }
        }
        self.urls = self.base_urls.get(environment, self.base_urls["local"])
        self.session = requests.Session()
        self.session.timeout = 30
        self.failed_tests = []
        
    def run_all_tests(self) -> bool:
        """Run all smoke tests"""
        print(f"Running smoke tests for {self.environment} environment...")
        print("=" * 60)
        
        tests = [
            self.test_auth_service_health,
            self.test_timetable_service_health,
            self.test_analytics_service_health,
            self.test_frontend_access,
            self.test_auth_login,
            self.test_timetable_generation,
            self.test_analytics_data,
            self.test_service_communication
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                self.failed_tests.append(f"{test.__name__}: {str(e)}")
        
        self.print_results()
        return len(self.failed_tests) == 0
    
    def test_auth_service_health(self):
        """Test Auth Service health endpoint"""
        print("Testing Auth Service health...")
        url = f"{self.urls['auth']}/health"
        response = self.session.get(url)
        assert response.status_code == 200, f"Auth Service health check failed: {response.status_code}"
        data = response.json()
        assert data.get("status") == "healthy", "Auth Service not healthy"
        print("  Auth Service: OK")
    
    def test_timetable_service_health(self):
        """Test Timetable Service health endpoint"""
        print("Testing Timetable Service health...")
        url = f"{self.urls['timetable']}/health"
        response = self.session.get(url)
        assert response.status_code == 200, f"Timetable Service health check failed: {response.status_code}"
        data = response.json()
        assert data.get("status") == "healthy", "Timetable Service not healthy"
        print("  Timetable Service: OK")
    
    def test_analytics_service_health(self):
        """Test Analytics Service health endpoint"""
        print("Testing Analytics Service health...")
        url = f"{self.urls['analytics']}/health"
        response = self.session.get(url)
        assert response.status_code == 200, f"Analytics Service health check failed: {response.status_code}"
        data = response.json()
        assert data.get("status") == "healthy", "Analytics Service not healthy"
        print("  Analytics Service: OK")
    
    def test_frontend_access(self):
        """Test Frontend accessibility"""
        print("Testing Frontend access...")
        url = self.urls['frontend']
        response = self.session.get(url)
        assert response.status_code == 200, f"Frontend access failed: {response.status_code}"
        assert "TimetableDS" in response.text, "Frontend content not found"
        print("  Frontend: OK")
    
    def test_auth_login(self):
        """Test authentication login"""
        print("Testing Auth login...")
        url = f"{self.urls['auth']}/login"
        payload = {"username": "admin", "password": "admin"}
        response = self.session.post(url, json=payload)
        assert response.status_code == 200, f"Auth login failed: {response.status_code}"
        data = response.json()
        assert "access_token" in data, "No access token returned"
        assert "user" in data, "No user data returned"
        # Store token for subsequent requests
        self.session.headers.update({"Authorization": f"Bearer {data['access_token']}"})
        print("  Auth Login: OK")
    
    def test_timetable_generation(self):
        """Test timetable generation"""
        print("Testing Timetable generation...")
        url = f"{self.urls['timetable']}/generate"
        payload = {
            "subjects_count": 10,
            "teachers_count": 5,
            "rooms_count": 3,
            "students_count": 50
        }
        response = self.session.post(url, json=payload)
        assert response.status_code == 200, f"Timetable generation failed: {response.status_code}"
        data = response.json()
        assert data.get("success") is True, "Timetable generation not successful"
        assert "timetable" in data, "No timetable data returned"
        print("  Timetable Generation: OK")
    
    def test_analytics_data(self):
        """Test analytics data retrieval"""
        print("Testing Analytics data...")
        url = f"{self.urls['analytics']}/workload/sample-timetable"
        response = self.session.get(url)
        assert response.status_code == 200, f"Analytics data failed: {response.status_code}"
        data = response.json()
        assert "teacher_workloads" in data, "No teacher workload data returned"
        assert len(data["teacher_workloads"]) > 0, "Empty teacher workload data"
        
        url = f"{self.urls['analytics']}/room-utilization/sample-timetable"
        response = self.session.get(url)
        assert response.status_code == 200, f"Room utilization data failed: {response.status_code}"
        data = response.json()
        assert "room_utilizations" in data, "No room utilization data returned"
        assert len(data["room_utilizations"]) > 0, "Empty room utilization data"
        print("  Analytics Data: OK")
    
    def test_service_communication(self):
        """Test inter-service communication"""
        print("Testing Service communication...")
        # Test that timetable service can communicate with auth service
        url = f"{self.urls['timetable']}/timetables"
        response = self.session.get(url)
        assert response.status_code == 200, f"Service communication failed: {response.status_code}"
        data = response.json()
        assert isinstance(data, list), "Invalid response format"
        print("  Service Communication: OK")
    
    def print_results(self):
        """Print test results"""
        print("\n" + "=" * 60)
        print("SMOKE TEST RESULTS")
        print("=" * 60)
        
        if not self.failed_tests:
            print("All tests passed! Services are healthy.")
            return True
        else:
            print(f"{len(self.failed_tests)} tests failed:")
            for i, failure in enumerate(self.failed_tests, 1):
                print(f"  {i}. {failure}")
            return False

def main():
    parser = argparse.ArgumentParser(description="Run smoke tests for Timetable Generator")
    parser.add_argument(
        "--environment",
        choices=["local", "staging", "production"],
        default="local",
        help="Environment to test"
    )
    
    args = parser.parse_args()
    
    smoke_tests = SmokeTests(args.environment)
    success = smoke_tests.run_all_tests()
    
    if not success:
        sys.exit(1)
    else:
        print("All smoke tests passed successfully!")

if __name__ == "__main__":
    main()
