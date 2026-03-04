#!/usr/bin/env python3
"""
🧪 VFS Automated Testing System - Continuous Quality Assurance
Automated testing, validation, and system verification for production environment
"""

import asyncio
import requests
import json
import time
import random
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
import subprocess

class AutomatedTester:
    """Comprehensive automated testing system"""
    
    def __init__(self):
        self.api_port = 8001
        self.base_url = f"http://localhost:{self.api_port}"
        self.test_results = []
        self.setup_logging()
        
    def setup_logging(self):
        """Setup testing logger"""
        log_dir = Path("logs/testing")
        log_dir.mkdir(exist_ok=True, parents=True)
        
        self.logger = logging.getLogger("VFS_Tester")
        self.logger.setLevel(logging.INFO)
        
        log_file = log_dir / f"testing_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        
    def log_test_result(self, test_name: str, success: bool, duration: float, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        self.logger.info(f"{status} | {test_name} | {duration:.3f}s | {details}")
        
        self.test_results.append({
            "test_name": test_name,
            "success": success,
            "duration": duration,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
    
    async def test_api_health(self) -> bool:
        """Test API health endpoint"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/health", timeout=5)
            duration = time.time() - start_time
            
            success = response.status_code == 200
            details = f"HTTP {response.status_code}, Response: {response.text[:100]}"
            
            self.log_test_result("API Health Check", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("API Health Check", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_api_root(self) -> bool:
        """Test API root endpoint"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/", timeout=5)
            duration = time.time() - start_time
            
            success = response.status_code == 200
            if success:
                data = response.json()
                success = data.get("status") == "running"
                details = f"Status: {data.get('status')}, Active Scans: {data.get('active_scans', 0)}"
            else:
                details = f"HTTP {response.status_code}"
            
            self.log_test_result("API Root Endpoint", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("API Root Endpoint", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_scan_lifecycle(self) -> bool:
        """Test complete scan lifecycle (start -> status -> stop)"""
        try:
            # Test scan start
            start_time = time.time()
            scan_data = {
                "city": f"test_city_{random.randint(1000, 9999)}",
                "country": "netherlands",
                "user_email": "test@test.com",
                "notification_preferences": {
                    "telegram": False,
                    "email": False,
                    "sound": False
                }
            }
            
            response = requests.post(
                f"{self.base_url}/appointments/start",
                json=scan_data,
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test_result("Scan Lifecycle", False, time.time() - start_time, f"Start failed: HTTP {response.status_code}")
                return False
            
            data = response.json()
            request_id = data.get("request_id")
            
            if not request_id:
                self.log_test_result("Scan Lifecycle", False, time.time() - start_time, "No request_id returned")
                return False
            
            # Wait a moment for scan to initialize
            await asyncio.sleep(2)
            
            # Test status check
            status_response = requests.get(f"{self.base_url}/appointments/status/{request_id}", timeout=5)
            
            if status_response.status_code != 200:
                self.log_test_result("Scan Lifecycle", False, time.time() - start_time, f"Status check failed: HTTP {status_response.status_code}")
                return False
            
            status_data = status_response.json()
            if status_data.get("status") != "scanning":
                self.log_test_result("Scan Lifecycle", False, time.time() - start_time, f"Unexpected status: {status_data.get('status')}")
                return False
            
            # Test scan stop
            stop_response = requests.post(f"{self.base_url}/appointments/stop/{request_id}", timeout=5)
            
            if stop_response.status_code != 200:
                self.log_test_result("Scan Lifecycle", False, time.time() - start_time, f"Stop failed: HTTP {stop_response.status_code}")
                return False
            
            duration = time.time() - start_time
            self.log_test_result("Scan Lifecycle", True, duration, f"Request ID: {request_id}")
            return True
            
        except Exception as e:
            self.log_test_result("Scan Lifecycle", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_list_scans(self) -> bool:
        """Test listing active scans"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/appointments/list", timeout=5)
            duration = time.time() - start_time
            
            success = response.status_code == 200
            if success:
                data = response.json()
                success = "active_scans" in data and "count" in data
                details = f"Found {data.get('count', 0)} active scans"
            else:
                details = f"HTTP {response.status_code}"
            
            self.log_test_result("List Active Scans", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("List Active Scans", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_notification_system(self) -> bool:
        """Test notification system"""
        try:
            start_time = time.time()
            test_data = {
                "message": f"Test notification {datetime.now().strftime('%H:%M:%S')}",
                "telegram": False,
                "email": False,
                "sound": False
            }
            
            response = requests.post(
                f"{self.base_url}/test/notification",
                params=test_data,
                timeout=10
            )
            duration = time.time() - start_time
            
            success = response.status_code == 200
            if success:
                data = response.json()
                success = data.get("success", False)
                details = data.get("message", "No message")
            else:
                details = f"HTTP {response.status_code}"
            
            self.log_test_result("Notification System", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("Notification System", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_log_endpoints(self) -> bool:
        """Test logging endpoints"""
        try:
            # Test log stats
            start_time = time.time()
            stats_response = requests.get(f"{self.base_url}/logs/stats", timeout=5)
            
            if stats_response.status_code != 200:
                self.log_test_result("Log Endpoints", False, time.time() - start_time, f"Stats failed: HTTP {stats_response.status_code}")
                return False
            
            # Test recent logs
            recent_response = requests.get(f"{self.base_url}/logs/recent?limit=10", timeout=5)
            
            if recent_response.status_code != 200:
                self.log_test_result("Log Endpoints", False, time.time() - start_time, f"Recent failed: HTTP {recent_response.status_code}")
                return False
            
            duration = time.time() - start_time
            recent_data = recent_response.json()
            details = f"Found {recent_data.get('count', 0)} recent logs"
            
            self.log_test_result("Log Endpoints", True, duration, details)
            return True
            
        except Exception as e:
            self.log_test_result("Log Endpoints", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_error_handling(self) -> bool:
        """Test error handling with invalid requests"""
        try:
            start_time = time.time()
            
            # Test invalid endpoint
            response1 = requests.get(f"{self.base_url}/invalid/endpoint", timeout=5)
            
            # Test invalid scan request
            response2 = requests.post(
                f"{self.base_url}/appointments/start",
                json={"invalid": "data"},
                timeout=5
            )
            
            # Test non-existent scan status
            response3 = requests.get(f"{self.base_url}/appointments/status/invalid_id", timeout=5)
            
            duration = time.time() - start_time
            
            # All should return appropriate error codes
            success = (response1.status_code == 404 and 
                      response2.status_code in [400, 422] and  # Validation error
                      response3.status_code == 404)
            
            details = f"Responses: {response1.status_code}, {response2.status_code}, {response3.status_code}"
            
            self.log_test_result("Error Handling", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("Error Handling", False, 0, f"Exception: {str(e)}")
            return False
    
    async def test_performance(self) -> bool:
        """Test API performance under load"""
        try:
            start_time = time.time()
            
            # Send 10 concurrent health check requests
            tasks = []
            for _ in range(10):
                tasks.append(self._single_health_check())
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count successful requests
            successful = sum(1 for r in results if isinstance(r, bool) and r)
            duration = time.time() - start_time
            
            success = successful >= 8  # At least 80% success rate
            details = f"Successful: {successful}/10 requests, Avg time: {duration/10:.3f}s"
            
            self.log_test_result("Performance Test", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("Performance Test", False, 0, f"Exception: {str(e)}")
            return False
    
    async def _single_health_check(self) -> bool:
        """Single health check for performance testing"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    async def test_memory_usage(self) -> bool:
        """Test memory usage patterns"""
        try:
            import psutil
            
            start_time = time.time()
            
            # Get initial memory
            initial_memory = psutil.virtual_memory().percent
            
            # Create and destroy several scan requests
            for i in range(5):
                scan_data = {
                    "city": f"memory_test_{i}",
                    "country": "netherlands",
                    "user_email": "memtest@test.com",
                    "notification_preferences": {
                        "telegram": False,
                        "email": False,
                        "sound": False
                    }
                }
                
                # Start scan
                response = requests.post(f"{self.base_url}/appointments/start", json=scan_data, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    request_id = data.get("request_id")
                    
                    # Wait briefly
                    await asyncio.sleep(0.5)
                    
                    # Stop scan
                    if request_id:
                        requests.post(f"{self.base_url}/appointments/stop/{request_id}", timeout=5)
            
            # Check final memory
            final_memory = psutil.virtual_memory().percent
            memory_increase = final_memory - initial_memory
            
            duration = time.time() - start_time
            success = memory_increase < 5.0  # Less than 5% increase
            details = f"Memory change: {memory_increase:+.1f}% (Initial: {initial_memory:.1f}%, Final: {final_memory:.1f}%)"
            
            self.log_test_result("Memory Usage Test", success, duration, details)
            return success
            
        except Exception as e:
            self.log_test_result("Memory Usage Test", False, 0, f"Exception: {str(e)}")
            return False
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all automated tests"""
        self.logger.info("🧪 Starting Automated Test Suite")
        
        tests = [
            ("API Health", self.test_api_health),
            ("API Root", self.test_api_root),
            ("Scan Lifecycle", self.test_scan_lifecycle),
            ("List Scans", self.test_list_scans),
            ("Notification System", self.test_notification_system),
            ("Log Endpoints", self.test_log_endpoints),
            ("Error Handling", self.test_error_handling),
            ("Performance", self.test_performance),
            ("Memory Usage", self.test_memory_usage)
        ]
        
        results = {}
        start_time = time.time()
        
        for test_name, test_func in tests:
            self.logger.info(f"Running test: {test_name}")
            try:
                result = await test_func()
                results[test_name] = result
            except Exception as e:
                self.logger.error(f"Test {test_name} crashed: {e}")
                results[test_name] = False
            
            # Brief pause between tests
            await asyncio.sleep(1)
        
        total_duration = time.time() - start_time
        passed = sum(results.values())
        total = len(results)
        
        summary = {
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "success_rate": (passed / total) * 100 if total > 0 else 0,
            "total_duration": total_duration,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        self.logger.info(f"🏁 Test Suite Complete: {passed}/{total} passed ({summary['success_rate']:.1f}%)")
        return summary
    
    async def continuous_testing(self, interval_minutes: int = 5):
        """Run continuous testing during production mission"""
        self.logger.info(f"🔄 Starting continuous testing (every {interval_minutes} minutes)")
        
        test_count = 0
        while True:
            try:
                test_count += 1
                self.logger.info(f"🧪 Running test cycle #{test_count}")
                
                results = await self.run_all_tests()
                
                # Log summary
                if results['success_rate'] < 80:
                    self.logger.warning(f"⚠️ Low success rate: {results['success_rate']:.1f}%")
                else:
                    self.logger.info(f"✅ Test cycle complete: {results['success_rate']:.1f}% success")
                
                # Wait for next cycle
                await asyncio.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                self.logger.info("🛑 Continuous testing stopped by user")
                break
            except Exception as e:
                self.logger.error(f"❌ Error in continuous testing: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry

def main():
    """Command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description="VFS Automated Testing System")
    parser.add_argument("--continuous", action="store_true", help="Run continuous testing")
    parser.add_argument("--interval", type=int, default=5, help="Test interval in minutes (default: 5)")
    parser.add_argument("--single", action="store_true", help="Run single test suite")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    
    args = parser.parse_args()
    
    tester = AutomatedTester()
    
    async def run_tests():
        if args.continuous:
            await tester.continuous_testing(args.interval)
        else:
            results = await tester.run_all_tests()
            
            if args.json:
                print(json.dumps(results, indent=2))
            else:
                print(f"\n🧪 TEST RESULTS SUMMARY")
                print("=" * 50)
                print(f"Total Tests: {results['total_tests']}")
                print(f"Passed: {results['passed']}")
                print(f"Failed: {results['failed']}")
                print(f"Success Rate: {results['success_rate']:.1f}%")
                print(f"Total Duration: {results['total_duration']:.2f}s")
                print("\nIndividual Results:")
                for test_name, success in results['results'].items():
                    status = "✅ PASS" if success else "❌ FAIL"
                    print(f"  {status} {test_name}")
    
    asyncio.run(run_tests())

if __name__ == "__main__":
    main()