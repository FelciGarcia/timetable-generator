from locust import HttpUser, task, between
import json
import random
import time
from config import TEST_SCENARIOS, DEFAULT_CREDENTIALS

class TimetableUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Called when a simulated user starts"""
        # Login and store token
        self.token = None
        self.user_role = None
        self.login()
    
    def login(self):
        """Login as a random user role"""
        # Choose random user role
        role = random.choice(["admin", "faculty", "student"])
        self.user_role = role
        
        # Get credentials
        credentials = DEFAULT_CREDENTIALS[role]
        
        # Login request
        response = self.client.post(
            "/auth/login",
            json={
                "username": credentials["username"],
                "password": credentials["password"]
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            print(f"Login failed for role {role}: {response.text}")
    
    @task(3)
    def view_timetables(self):
        """View all timetables"""
        if not self.token:
            self.login()
        
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
    
    @task(2)
    def get_timetable_statistics(self):
        """Get timetable statistics"""
        if not self.token:
            self.login()
        
        # First get a timetable ID
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
        
        if response.status_code == 200 and response.json():
            timetable_id = response.json()[0]["id"]
            
            # Get statistics
            response = self.client.get(
                f"/api/timetable/statistics/{timetable_id}",
                headers=self.headers
            )
    
    @task(2)
    def view_analytics(self):
        """View analytics dashboard"""
        if not self.token:
            self.login()
        
        # First get a timetable ID
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
        
        if response.status_code == 200 and response.json():
            timetable_id = response.json()[0]["id"]
            
            # Get analytics dashboard
            response = self.client.get(
                f"/api/analytics/dashboard/{timetable_id}",
                headers=self.headers
            )
    
    @task(1)
    def generate_timetable_small(self):
        """Generate small timetable (admin only)"""
        if not self.token or self.user_role != "admin":
            self.login()
            if self.user_role != "admin":
                return
        
        scenario = TEST_SCENARIOS["small"]
        
        response = self.client.post(
            "/api/timetable/generate",
            json={
                "name": f"Load Test Small {int(time.time())}",
                "config": {
                    "subjects_count": scenario["subjects_count"],
                    "teachers_count": scenario["teachers_count"],
                    "rooms_count": scenario["rooms_count"],
                    "students_count": scenario["students_count"]
                }
            },
            headers=self.headers
        )
    
    @task(1)
    def generate_timetable_medium(self):
        """Generate medium timetable (admin only)"""
        if not self.token or self.user_role != "admin":
            self.login()
            if self.user_role != "admin":
                return
        
        scenario = TEST_SCENARIOS["medium"]
        
        response = self.client.post(
            "/api/timetable/generate",
            json={
                "name": f"Load Test Medium {int(time.time())}",
                "config": {
                    "subjects_count": scenario["subjects_count"],
                    "teachers_count": scenario["teachers_count"],
                    "rooms_count": scenario["rooms_count"],
                    "students_count": scenario["students_count"]
                }
            },
            headers=self.headers
        )
    
    @task(1)
    def generate_timetable_large(self):
        """Generate large timetable (admin only)"""
        if not self.token or self.user_role != "admin":
            self.login()
            if self.user_role != "admin":
                return
        
        scenario = TEST_SCENARIOS["large"]
        
        response = self.client.post(
            "/api/timetable/generate",
            json={
                "name": f"Load Test Large {int(time.time())}",
                "config": {
                    "subjects_count": scenario["subjects_count"],
                    "teachers_count": scenario["teachers_count"],
                    "rooms_count": scenario["rooms_count"],
                    "students_count": scenario["students_count"]
                }
            },
            headers=self.headers
        )
    
    @task(1)
    def export_timetable_csv(self):
        """Export timetable as CSV"""
        if not self.token:
            self.login()
        
        # First get a timetable ID
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
        
        if response.status_code == 200 and response.json():
            timetable_id = response.json()[0]["id"]
            
            # Export CSV
            response = self.client.get(
                f"/api/timetable/timetables/{timetable_id}/export/csv",
                headers=self.headers
            )
    
    @task(1)
    def check_health_endpoints(self):
        """Check health endpoints of all services"""
        # Auth service health
        self.client.get("/auth/health")
        
        # Timetable service health
        self.client.get("/api/timetable/health")
        
        # Analytics service health
        self.client.get("/api/analytics/health")
        
        # API Gateway health
        self.client.get("/health")

class AdminUser(HttpUser):
    wait_time = between(2, 5)
    weight = 1
    
    def on_start(self):
        """Admin user focused on timetable generation"""
        self.token = None
        self.login()
    
    def login(self):
        """Login as admin"""
        credentials = DEFAULT_CREDENTIALS["admin"]
        
        response = self.client.post(
            "/auth/login",
            json={
                "username": credentials["username"],
                "password": credentials["password"]
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task
    def generate_various_timetables(self):
        """Generate timetables of different sizes"""
        if not self.token:
            self.login()
        
        # Choose random scenario
        scenario_name = random.choice(["small", "medium", "large"])
        scenario = TEST_SCENARIOS[scenario_name]
        
        start_time = time.time()
        
        response = self.client.post(
            "/api/timetable/generate",
            json={
                "name": f"Admin Test {scenario_name} {int(time.time())}",
                "config": {
                    "subjects_count": scenario["subjects_count"],
                    "teachers_count": scenario["teachers_count"],
                    "rooms_count": scenario["rooms_count"],
                    "students_count": scenario["students_count"]
                }
            },
            headers=self.headers
        )
        
        end_time = time.time()
        generation_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        if response.status_code == 200:
            data = response.json()
            reported_time = data.get("generation_time_ms", 0)
            print(f"Generated {scenario_name} timetable: {generation_time:.2f}ms (reported: {reported_time}ms)")
        else:
            print(f"Failed to generate {scenario_name} timetable: {response.text}")

class StudentUser(HttpUser):
    wait_time = between(3, 6)
    weight = 3
    
    def on_start(self):
        """Student user focused on viewing"""
        self.token = None
        self.login()
    
    def login(self):
        """Login as student"""
        credentials = DEFAULT_CREDENTIALS["student"]
        
        response = self.client.post(
            "/auth/login",
            json={
                "username": credentials["username"],
                "password": credentials["password"]
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task(3)
    def view_timetables(self):
        """View available timetables"""
        if not self.token:
            self.login()
        
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
    
    @task(2)
    def view_specific_timetable(self):
        """View a specific timetable"""
        if not self.token:
            self.login()
        
        # Get timetables list
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
        
        if response.status_code == 200 and response.json():
            timetable_id = response.json()[0]["id"]
            
            # View specific timetable
            response = self.client.get(
                f"/api/timetable/timetables/{timetable_id}",
                headers=self.headers
            )
    
    @task(1)
    def view_analytics(self):
        """View analytics for timetables"""
        if not self.token:
            self.login()
        
        # Get timetables list
        response = self.client.get(
            "/api/timetable/timetables",
            headers=self.headers
        )
        
        if response.status_code == 200 and response.json():
            timetable_id = response.json()[0]["id"]
            
            # View analytics
            response = self.client.get(
                f"/api/analytics/dashboard/{timetable_id}",
                headers=self.headers
            )
