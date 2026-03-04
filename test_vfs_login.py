#!/usr/bin/env python3
"""
🔐 VFS Global Login Test Script
Test VFS login system with provided credentials
"""

import asyncio
import sys
import os
import traceback
from pathlib import Path
from datetime import datetime

# Set environment variables for testing
os.environ['VFS_EMAIL'] = 'me@eyupyilmaz.com'
os.environ['VFS_PASSWORD'] = 'EyupM165348545?'
os.environ['TELEGRAM_BOT_TOKEN'] = 'test_token'  # Dummy for testing
os.environ['TELEGRAM_CHAT_ID'] = 'test_chat'     # Dummy for testing
os.environ['HEADLESS'] = 'true'
os.environ['DEBUG'] = 'true'

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

async def test_vfs_login():
    """Test VFS Global login system"""
    
    print("🔐 VFS Global Login Test Starting...")
    print(f"⏰ Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # Import backend modules
        from backend.core.authentication import SessionManager
        from test_office_config import create_office_config
        
        print("✅ Backend modules imported successfully")
        
        # Test credentials
        email = "me@eyupyilmaz.com"
        password = "EyupM165348545?"
        
        print(f"📧 Test Email: {email}")
        print(f"🔑 Test Password: {'*' * len(password)}")
        
        # Create test office config
        office_config = create_office_config("ankara")
        
        print(f"🏢 Test Office: {office_config.full_name}")
        print(f"🌐 VFS URL: {office_config.base_url}")
        print(f"📅 Appointment URL: {office_config.appointment_url}")
        
        # Create session manager
        session_manager = SessionManager(office_config)
        print("✅ Session Manager created")
        
        # Initialize driver
        print("🚀 Initializing Chrome driver...")
        if await session_manager.initialize_driver():
            print("✅ Chrome driver initialized successfully")
        else:
            print("❌ Chrome driver initialization failed")
            return False
        
        # Test login
        print("🔐 Testing VFS login...")
        login_result = await session_manager.login(email, password)
        
        if login_result:
            print("✅ VFS Login SUCCESSFUL!")
            print(f"📝 Session valid until: {session_manager.login_time}")
            
            # Test session validation
            print("🔍 Validating session...")
            if await session_manager.is_session_valid():
                print("✅ Session validation SUCCESSFUL!")
            else:
                print("⚠️ Session validation failed")
                
        else:
            print("❌ VFS Login FAILED!")
            print("Possible reasons:")
            print("- Invalid credentials")
            print("- VFS website changes")
            print("- Network issues")
            print("- CAPTCHA blocking")
            
        # Cleanup
        print("🧹 Cleaning up...")
        await session_manager.close()
        print("✅ Cleanup complete")
        
        return login_result
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Make sure all dependencies are installed")
        traceback.print_exc()
        return False
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        traceback.print_exc()
        return False

async def test_multiple_sessions():
    """Test multiple VFS office sessions"""
    
    print("\n🔄 Testing Multiple VFS Office Sessions...")
    
    try:
        from backend.core.authentication import MultiSessionManager
        from test_office_config import create_office_config
        
        # Skip multi-session test for now
        print("⏭️ Multi-session test skipped for initial testing")
        print("   Will be enabled after single session test passes")
        
    except Exception as e:
        print(f"❌ Multi-session test error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    print("🎯 VFS Global Login System Test")
    print("=" * 60)
    
    try:
        # Single session test
        result = asyncio.run(test_vfs_login())
        
        if result:
            print("\n🎉 LOGIN TEST PASSED!")
            
            # Multiple sessions test
            asyncio.run(test_multiple_sessions())
            
        else:
            print("\n💥 LOGIN TEST FAILED!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        sys.exit(1)