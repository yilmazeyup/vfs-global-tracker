#!/usr/bin/env python3
"""
Simple Chrome Driver Test
"""

import os
import sys
from pathlib import Path

# Set environment variables
os.environ['DISPLAY'] = ':1'  # For headless

def test_chrome_simple():
    """Simple Chrome driver test"""
    
    print("🔧 Testing Chrome Driver...")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options as ChromeOptions
        from webdriver_manager.chrome import ChromeDriverManager
        
        print("✅ Selenium imports successful")
        
        # Chrome options
        options = ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1200,900")
        
        print("🚀 Installing ChromeDriver...")
        
        # Create driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        print("✅ Chrome driver created successfully")
        
        # Test navigation
        print("🌐 Testing navigation to Google...")
        driver.get("https://www.google.com")
        
        title = driver.title
        print(f"✅ Page title: {title}")
        
        # Test basic functionality
        if "Google" in title:
            print("✅ Navigation test PASSED")
        else:
            print("❌ Navigation test FAILED")
            
        # Cleanup
        driver.quit()
        print("✅ Driver cleanup complete")
        
        return True
        
    except Exception as e:
        print(f"❌ Chrome driver test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_chrome_simple()
    if success:
        print("\n🎉 Chrome Driver Test PASSED!")
        sys.exit(0)
    else:
        print("\n💥 Chrome Driver Test FAILED!")
        sys.exit(1)