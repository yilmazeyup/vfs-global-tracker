"""
VFS API Server Test Suite
Comprehensive testing for all endpoints
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:3002"

def test_endpoint(method, endpoint, data=None, expected_status=200):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n🧪 Testing {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data, headers={"Content-Type": "application/json"})
        elif method == "DELETE":
            response = requests.delete(url)
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == expected_status:
            print("   ✅ PASS")
        else:
            print(f"   ❌ FAIL - Expected {expected_status}, got {response.status_code}")
        
        # Print response for successful calls
        if response.status_code < 400:
            try:
                result = response.json()
                if method == "GET" and "appointments" in result:
                    print(f"   📊 Found {len(result['appointments'])} appointments")
                elif method == "POST" and "request_id" in result:
                    print(f"   🆔 Request ID: {result['request_id']}")
                else:
                    print(f"   📄 Response keys: {list(result.keys())}")
                return result
            except:
                print(f"   📄 Response: {response.text[:200]}")
        
        return response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
        
    except Exception as e:
        print(f"   💥 ERROR: {e}")
        return {}

def run_comprehensive_test():
    """Run comprehensive API test suite"""
    print("🚀 VFS API Server - Comprehensive Test Suite")
    print("=" * 60)
    
    # 1. Health checks
    print("\n📍 HEALTH CHECKS")
    test_endpoint("GET", "/")
    test_endpoint("GET", "/health")
    test_endpoint("GET", "/offices")
    test_endpoint("GET", "/stats")
    
    # 2. Start appointment scan
    print("\n📍 APPOINTMENT SCANNING")
    scan_data = {
        "city": "ankara",
        "user_email": "comprehensive_test@example.com",
        "scan_interval_minutes": 10,
        "max_scans": 50,
        "notes": "Comprehensive test scan"
    }
    
    scan_result = test_endpoint("POST", "/appointments/start", scan_data)
    request_id = scan_result.get("request_id", "")
    
    if request_id:
        print(f"\n   🎯 Created scan request: {request_id}")
        
        # Wait for background scan
        print("   ⏳ Waiting 3 seconds for background scan...")
        time.sleep(3)
        
        # 3. Check scan status
        print("\n📍 SCAN STATUS CHECK")
        test_endpoint("GET", f"/appointments/{request_id}")
        
        # 4. Test with appointments (mock)
        print("\n📍 TESTING WITH MOCK APPOINTMENTS")
        mock_scan_data = {
            "city": "istanbul",
            "user_email": "mock_test@example.com",
            "scan_interval_minutes": 5
        }
        
        # Try multiple scans to potentially get mock appointments
        for i in range(3):
            print(f"\n   🔄 Mock scan attempt {i+1}/3")
            mock_result = test_endpoint("POST", "/appointments/start", mock_scan_data)
            mock_request_id = mock_result.get("request_id", "")
            
            if mock_request_id:
                time.sleep(3)  # Wait for background scan
                status_result = test_endpoint("GET", f"/appointments/{mock_request_id}")
                
                if status_result.get("appointments"):
                    print(f"   🎉 Found {len(status_result['appointments'])} appointments!")
                    break
                else:
                    print("   📭 No appointments found, trying again...")
        
        # 5. Stop scan
        print("\n📍 STOP SCAN")
        test_endpoint("DELETE", f"/appointments/{request_id}")
    
    # 6. Error handling tests
    print("\n📍 ERROR HANDLING")
    test_endpoint("GET", "/appointments/nonexistent_id", expected_status=404)
    test_endpoint("POST", "/appointments/start", {"city": "invalid_city"}, expected_status=400)
    test_endpoint("POST", "/appointments/start", {"city": "istanbul", "user_email": "invalid_email"}, expected_status=422)
    
    # 7. Final stats
    print("\n📍 FINAL SYSTEM STATS")
    final_stats = test_endpoint("GET", "/stats")
    
    print("\n" + "=" * 60)
    print("🎯 TEST SUMMARY")
    if final_stats:
        print(f"   📊 Active scans: {final_stats.get('active_scans', 'N/A')}")
        print(f"   📈 Scans last hour: {final_stats.get('scans_last_hour', 'N/A')}")
        print(f"   🏢 City breakdown: {len(final_stats.get('city_breakdown', []))}")
    
    print("✅ Comprehensive test completed!")
    print(f"🕒 Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    run_comprehensive_test()