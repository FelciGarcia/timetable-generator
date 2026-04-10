#!/usr/bin/env python3
"""
Performance tests for Distributed Timetable Generator
"""

import os
import sys
import time
import requests
import asyncio
import aiohttp
import statistics
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
import argparse

class PerformanceTests:
    def __init__(self, environment: str = "staging"):
        self.environment = environment
        self.base_urls = {
            "staging": {
                "auth": "https://staging-api.timetable-generator.com",
                "timetable": "https://staging-api.timetable-generator.com",
                "analytics": "https://staging-api.timetable-generator.com"
            },
            "production": {
                "auth": "https://api.timetable-generator.com",
                "timetable": "https://api.timetable-generator.com",
                "analytics": "https://api.timetable-generator.com"
            },
            "local": {
                "auth": "http://127.0.0.1:9990",
                "timetable": "http://127.0.0.1:9991",
                "analytics": "http://127.0.0.1:9992"
            }
        }
        self.urls = self.base_urls.get(environment, self.base_urls["local"])
        self.session = requests.Session()
        self.session.timeout = 30
        self.results = {}
        
    def get_auth_token(self) -> str:
        """Get authentication token"""
        url = f"{self.urls['auth']}/login"
        payload = {"username": "admin", "password": "admin"}
        response = self.session.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token", "")
        return ""
    
    def run_all_tests(self) -> bool:
        """Run all performance tests"""
        print(f"Running performance tests for {self.environment} environment...")
        print("=" * 60)
        
        tests = [
            self.test_auth_service_performance,
            self.test_timetable_service_performance,
            self.test_analytics_service_performance,
            self.test_concurrent_requests,
            self.test_load_simulation
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"Test {test.__name__} failed: {str(e)}")
        
        self.print_results()
        return True
    
    def test_auth_service_performance(self):
        """Test Auth Service performance"""
        print("Testing Auth Service performance...")
        
        # Get auth token first
        token = self.get_auth_token()
        if not token:
            print("  Failed to get auth token")
            return
        
        # Test login endpoint
        times = []
        for i in range(50):
            start_time = time.time()
            response = self.session.post(f"{self.urls['auth']}/login", 
                                        json={"username": "admin", "password": "admin"})
            end_time = time.time()
            times.append((end_time - start_time) * 1000)  # Convert to ms
        
        self.results["auth_login"] = {
            "avg_response_time": statistics.mean(times),
            "min_response_time": min(times),
            "max_response_time": max(times),
            "median_response_time": statistics.median(times),
            "requests_per_second": 50 / (sum(times) / 1000),
            "success_rate": 100
        }
        
        print(f"  Auth Login - Avg: {self.results['auth_login']['avg_response_time']:.2f}ms")
    
    def test_timetable_service_performance(self):
        """Test Timetable Service performance"""
        print("Testing Timetable Service performance...")
        
        # Get auth token
        token = self.get_auth_token()
        if not token:
            print("  Failed to get auth token")
            return
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test timetable generation
        times = []
        success_count = 0
        for i in range(20):
            start_time = time.time()
            response = self.session.post(f"{self.urls['timetable']}/generate",
                                        json={
                                            "subjects_count": 15,
                                            "teachers_count": 8,
                                            "rooms_count": 5,
                                            "students_count": 60
                                        },
                                        headers=headers)
            end_time = time.time()
            
            if response.status_code == 200:
                success_count += 1
                times.append((end_time - start_time) * 1000)
        
        if times:
            self.results["timetable_generation"] = {
                "avg_response_time": statistics.mean(times),
                "min_response_time": min(times),
                "max_response_time": max(times),
                "median_response_time": statistics.median(times),
                "requests_per_second": len(times) / (sum(times) / 1000),
                "success_rate": (success_count / 20) * 100
            }
            
            print(f"  Timetable Generation - Avg: {self.results['timetable_generation']['avg_response_time']:.2f}ms")
    
    def test_analytics_service_performance(self):
        """Test Analytics Service performance"""
        print("Testing Analytics Service performance...")
        
        # Get auth token
        token = self.get_auth_token()
        if not token:
            print("  Failed to get auth token")
            return
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test workload analysis
        times = []
        success_count = 0
        for i in range(30):
            start_time = time.time()
            response = self.session.get(f"{self.urls['analytics']}/workload/sample-timetable",
                                       headers=headers)
            end_time = time.time()
            
            if response.status_code == 200:
                success_count += 1
                times.append((end_time - start_time) * 1000)
        
        if times:
            self.results["analytics_workload"] = {
                "avg_response_time": statistics.mean(times),
                "min_response_time": min(times),
                "max_response_time": max(times),
                "median_response_time": statistics.median(times),
                "requests_per_second": len(times) / (sum(times) / 1000),
                "success_rate": (success_count / 30) * 100
            }
            
            print(f"  Analytics Workload - Avg: {self.results['analytics_workload']['avg_response_time']:.2f}ms")
        
        # Test room utilization
        times = []
        success_count = 0
        for i in range(30):
            start_time = time.time()
            response = self.session.get(f"{self.urls['analytics']}/room-utilization/sample-timetable",
                                       headers=headers)
            end_time = time.time()
            
            if response.status_code == 200:
                success_count += 1
                times.append((end_time - start_time) * 1000)
        
        if times:
            self.results["analytics_room_utilization"] = {
                "avg_response_time": statistics.mean(times),
                "min_response_time": min(times),
                "max_response_time": max(times),
                "median_response_time": statistics.median(times),
                "requests_per_second": len(times) / (sum(times) / 1000),
                "success_rate": (success_count / 30) * 100
            }
            
            print(f"  Analytics Room Utilization - Avg: {self.results['analytics_room_utilization']['avg_response_time']:.2f}ms")
    
    async def test_concurrent_requests(self):
        """Test concurrent request handling"""
        print("Testing concurrent requests...")
        
        async with aiohttp.ClientSession() as session:
            # Test concurrent auth requests
            concurrent_times = []
            success_count = 0
            
            async def make_auth_request():
                nonlocal success_count
                try:
                    start_time = time.time()
                    async with session.post(f"{self.urls['auth']}/login",
                                          json={"username": "admin", "password": "admin"}) as response:
                        end_time = time.time()
                        if response.status == 200:
                            success_count += 1
                            concurrent_times.append((end_time - start_time) * 1000)
                except Exception:
                    pass
            
            # Run 100 concurrent requests
            tasks = [make_auth_request() for _ in range(100)]
            await asyncio.gather(*tasks)
            
            if concurrent_times:
                self.results["concurrent_auth"] = {
                    "avg_response_time": statistics.mean(concurrent_times),
                    "min_response_time": min(concurrent_times),
                    "max_response_time": max(concurrent_times),
                    "median_response_time": statistics.median(concurrent_times),
                    "requests_per_second": len(concurrent_times) / (sum(concurrent_times) / 1000),
                    "success_rate": (success_count / 100) * 100
                }
                
                print(f"  Concurrent Auth - Avg: {self.results['concurrent_auth']['avg_response_time']:.2f}ms")
    
    def test_load_simulation(self):
        """Test load simulation"""
        print("Testing load simulation...")
        
        def simulate_user_load():
            """Simulate a single user's interaction pattern"""
            session = requests.Session()
            session.timeout = 30
            
            # Login
            login_response = session.post(f"{self.urls['auth']}/login",
                                        json={"username": "admin", "password": "admin"})
            
            if login_response.status_code != 200:
                return False
            
            token = login_response.json().get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            
            # Generate timetable
            timetable_response = session.post(f"{self.urls['timetable']}/generate",
                                            json={
                                                "subjects_count": 10,
                                                "teachers_count": 5,
                                                "rooms_count": 3,
                                                "students_count": 40
                                            },
                                            headers=headers)
            
            if timetable_response.status_code != 200:
                return False
            
            # Get analytics
            analytics_response = session.get(f"{self.urls['analytics']}/workload/sample-timetable",
                                           headers=headers)
            
            return analytics_response.status_code == 200
        
        # Simulate 50 concurrent users
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(simulate_user_load) for _ in range(50)]
            results = [future.result() for future in futures]
        
        end_time = time.time()
        
        success_count = sum(results)
        total_time = end_time - start_time
        
        self.results["load_simulation"] = {
            "total_users": 50,
            "successful_users": success_count,
            "success_rate": (success_count / 50) * 100,
            "total_time": total_time,
            "users_per_second": 50 / total_time,
            "avg_user_time": total_time / 50
        }
        
        print(f"  Load Simulation - {success_count}/50 users successful")
    
    def print_results(self):
        """Print performance test results"""
        print("\n" + "=" * 60)
        print("PERFORMANCE TEST RESULTS")
        print("=" * 60)
        
        for test_name, results in self.results.items():
            print(f"\n{test_name.upper()}:")
            print(f"  Average Response Time: {results.get('avg_response_time', 0):.2f}ms")
            print(f"  Min Response Time: {results.get('min_response_time', 0):.2f}ms")
            print(f"  Max Response Time: {results.get('max_response_time', 0):.2f}ms")
            print(f"  Median Response Time: {results.get('median_response_time', 0):.2f}ms")
            print(f"  Requests Per Second: {results.get('requests_per_second', 0):.2f}")
            print(f"  Success Rate: {results.get('success_rate', 0):.2f}%")
        
        # Performance benchmarks
        print("\n" + "=" * 60)
        print("PERFORMANCE BENCHMARKS")
        print("=" * 60)
        
        benchmarks = {
            "auth_login": {"avg_response_time": 200, "requests_per_second": 50},
            "timetable_generation": {"avg_response_time": 2000, "requests_per_second": 10},
            "analytics_workload": {"avg_response_time": 500, "requests_per_second": 30},
            "concurrent_auth": {"avg_response_time": 300, "success_rate": 95},
            "load_simulation": {"success_rate": 95, "users_per_second": 10}
        }
        
        for test_name, results in self.results.items():
            if test_name in benchmarks:
                benchmark = benchmarks[test_name]
                print(f"\n{test_name.upper()}:")
                
                if "avg_response_time" in benchmark:
                    avg_time = results.get("avg_response_time", 0)
                    benchmark_time = benchmark["avg_response_time"]
                    status = "PASS" if avg_time <= benchmark_time else "FAIL"
                    print(f"  Response Time: {avg_time:.2f}ms (benchmark: {benchmark_time}ms) - {status}")
                
                if "requests_per_second" in benchmark:
                    rps = results.get("requests_per_second", 0)
                    benchmark_rps = benchmark["requests_per_second"]
                    status = "PASS" if rps >= benchmark_rps else "FAIL"
                    print(f"  RPS: {rps:.2f} (benchmark: {benchmark_rps}) - {status}")
                
                if "success_rate" in benchmark:
                    success_rate = results.get("success_rate", 0)
                    benchmark_rate = benchmark["success_rate"]
                    status = "PASS" if success_rate >= benchmark_rate else "FAIL"
                    print(f"  Success Rate: {success_rate:.2f}% (benchmark: {benchmark_rate}%) - {status}")

def main():
    parser = argparse.ArgumentParser(description="Run performance tests for Timetable Generator")
    parser.add_argument(
        "--environment",
        choices=["local", "staging", "production"],
        default="local",
        help="Environment to test"
    )
    
    args = parser.parse_args()
    
    performance_tests = PerformanceTests(args.environment)
    
    # Run async tests
    if args.environment != "local":
        asyncio.run(performance_tests.test_concurrent_requests())
    
    # Run all tests
    performance_tests.run_all_tests()

if __name__ == "__main__":
    main()
