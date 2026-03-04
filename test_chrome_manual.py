#!/usr/bin/env python3
"""
Manual Chrome Driver Test with Chromium
"""

import os
import sys
import subprocess
from pathlib import Path

def find_chrome_binary():
    """Find Chrome/Chromium binary"""
    
    possible_paths = [
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable", 
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
        "/snap/bin/chromium",
        "/usr/bin/chrome"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            print(f"✅ Found Chrome binary: {path}")
            return path
            
    print("❌ No Chrome binary found")
    return None

def test_chrome_manual():
    """Manual Chrome test"""
    
    print("🔧 Testing Chrome Driver with Manual Binary...")
    
    try:
        # Find Chrome
        chrome_path = find_chrome_binary()
        if not chrome_path:
            return False
            
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options as ChromeOptions
        
        print("✅ Selenium imports successful")
        
        # Chrome options
        options = ChromeOptions()
        options.binary_location = chrome_path
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1200,900")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        
        print("🚀 Creating Chrome driver...")
        
        # Try to use system chromedriver if available
        try:
            # Check if chromedriver is in PATH
            result = subprocess.run(['which', 'chromedriver'], capture_output=True, text=True)
            if result.returncode == 0:
                chromedriver_path = result.stdout.strip()
                print(f"✅ Found system chromedriver: {chromedriver_path}")
            else:
                print("⚠️ No system chromedriver found, selenium will try to find one")
                chromedriver_path = None
        except:
            chromedriver_path = None
        
        if chromedriver_path:
            from selenium.webdriver.chrome.service import Service
            service = Service(chromedriver_path)
            driver = webdriver.Chrome(service=service, options=options)
        else:
            driver = webdriver.Chrome(options=options)
        
        print("✅ Chrome driver created successfully")
        
        # Test navigation
        print("🌐 Testing navigation...")
        driver.get("data:text/html,<html><head><title>Test Page</title></head><body><h1>Hello World</h1></body></html>")
        
        title = driver.title
        print(f"✅ Page title: {title}")
        
        # Test basic functionality
        if "Test Page" in title:
            print("✅ Basic functionality test PASSED")
        else:
            print("❌ Basic functionality test FAILED")
            
        # Cleanup
        driver.quit()
        print("✅ Driver cleanup complete")
        
        return True
        
    except Exception as e:
        print(f"❌ Chrome test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_chrome_manual()
    if success:
        print("\n🎉 Manual Chrome Test PASSED!")
        sys.exit(0)
    else:
        print("\n💥 Manual Chrome Test FAILED!")
        sys.exit(1)