#!/usr/bin/env python3
"""
🌐 VFS Global REST API Test
Test VFS API endpoints without browser automation
"""

import asyncio
import aiohttp
import requests
import json
import sys
from datetime import datetime
from urllib.parse import urljoin

class VFSAPITester:
    """VFS Global API Test Client"""
    
    def __init__(self):
        self.base_url = "https://visa.vfsglobal.com/tur/en/nld"
        self.session = None
        self.cookies = {}
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    async def initialize_session(self):
        """Initialize HTTP session"""
        
        print("🔌 Initializing HTTP session...")
        
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            self.session = aiohttp.ClientSession(
                connector=connector,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=30)
            )
            print("✅ HTTP session initialized")
            return True
            
        except Exception as e:
            print(f"❌ Session initialization failed: {e}")
            return False
    
    async def test_homepage(self):
        """Test VFS homepage accessibility"""
        
        print("🏠 Testing VFS homepage...")
        
        try:
            async with self.session.get(self.base_url) as response:
                print(f"📊 Status Code: {response.status}")
                print(f"📝 Content Type: {response.content_type}")
                
                if response.status == 200:
                    content = await response.text()
                    print(f"📄 Page Length: {len(content)} chars")
                    
                    # Check for VFS specific content
                    if "vfsglobal" in content.lower():
                        print("✅ VFS Homepage accessible")
                        return True
                    else:
                        print("⚠️ Page accessible but content seems wrong")
                        return False
                else:
                    print(f"❌ Homepage not accessible: {response.status}")
                    return False
                    
        except Exception as e:
            print(f"❌ Homepage test failed: {e}")
            return False
    
    async def test_login_page(self):
        """Test login page accessibility"""
        
        print("🔐 Testing login page...")
        
        try:
            login_url = urljoin(self.base_url, "/login")
            
            async with self.session.get(login_url) as response:
                print(f"📊 Login Status Code: {response.status}")
                
                if response.status == 200:
                    content = await response.text()
                    
                    # Check for login form elements
                    if "login" in content.lower() or "email" in content.lower():
                        print("✅ Login page accessible")
                        return True
                    else:
                        print("⚠️ Login page accessible but form not found")
                        return False
                else:
                    print(f"❌ Login page not accessible: {response.status}")
                    return False
                    
        except Exception as e:
            print(f"❌ Login page test failed: {e}")
            return False
    
    async def test_appointment_page(self):
        """Test appointment page"""
        
        print("📅 Testing appointment page...")
        
        try:
            appointment_url = urljoin(self.base_url, "/book-an-appointment")
            
            async with self.session.get(appointment_url) as response:
                print(f"📊 Appointment Status Code: {response.status}")
                
                if response.status in [200, 302, 401]:  # 401 means login required
                    print("✅ Appointment page reachable")
                    return True
                else:
                    print(f"❌ Appointment page error: {response.status}")
                    return False
                    
        except Exception as e:
            print(f"❌ Appointment page test failed: {e}")
            return False
    
    async def analyze_login_flow(self):
        """Analyze login flow and requirements"""
        
        print("🔍 Analyzing login flow...")
        
        try:
            # Try to access protected resource to understand auth requirements
            protected_urls = [
                "/dashboard",
                "/my-account", 
                "/book-appointment",
                "/appointments"
            ]
            
            for path in protected_urls:
                url = urljoin(self.base_url, path)
                try:
                    async with self.session.get(url) as response:
                        print(f"📍 {path}: Status {response.status}")
                        
                        if response.status == 302:
                            location = response.headers.get('Location', '')
                            print(f"   → Redirects to: {location}")
                            
                except Exception as e:
                    print(f"   ❌ {path}: {e}")
            
            return True
            
        except Exception as e:
            print(f"❌ Login flow analysis failed: {e}")
            return False
    
    async def test_api_endpoints(self):
        """Test potential API endpoints"""
        
        print("🛠️ Testing API endpoints...")
        
        api_paths = [
            "/api/appointments",
            "/api/availability", 
            "/api/auth/login",
            "/ajax/availability",
            "/services/appointment"
        ]
        
        for path in api_paths:
            try:
                url = urljoin(self.base_url, path)
                async with self.session.get(url) as response:
                    print(f"🔗 {path}: {response.status}")
                    
                    if response.status == 200:
                        try:
                            data = await response.json()
                            print(f"   📋 JSON response with {len(data)} items")
                        except:
                            text = await response.text()
                            print(f"   📄 Text response: {len(text)} chars")
                            
            except Exception as e:
                print(f"   ❌ {path}: Failed")
    
    async def close(self):
        """Close session"""
        if self.session:
            await self.session.close()
            print("✅ Session closed")

async def main():
    """Main test function"""
    
    print("🌐 VFS Global REST API Test")
    print("=" * 50)
    print(f"⏰ Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tester = VFSAPITester()
    
    try:
        # Initialize session
        if not await tester.initialize_session():
            return False
        
        # Test basic connectivity
        results = []
        
        results.append(await tester.test_homepage())
        results.append(await tester.test_login_page()) 
        results.append(await tester.test_appointment_page())
        
        # Analyze login flow
        await tester.analyze_login_flow()
        
        # Test API endpoints
        await tester.test_api_endpoints()
        
        # Summary
        print("\n📊 Test Summary:")
        print(f"   ✅ Successful tests: {sum(results)}/{len(results)}")
        
        if all(results):
            print("🎉 VFS API Connectivity: EXCELLENT")
        elif any(results):
            print("⚠️ VFS API Connectivity: PARTIAL")  
        else:
            print("💥 VFS API Connectivity: FAILED")
        
        return any(results)
        
    finally:
        await tester.close()

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        if success:
            print("\n🎉 VFS API TEST PASSED!")
            sys.exit(0)
        else:
            print("\n💥 VFS API TEST FAILED!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        sys.exit(1)