"""
VFS Global Tracker - Production Configuration
PostgreSQL Integration & API Server Settings
"""
import os
from datetime import datetime

# ===== DATABASE CONFIG =====
DATABASE_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "vfs_tracker",
    "user": "eyupyilmaz",
    "password": "HaberBulteni2026!",
    "pool_size": 10,
    "max_overflow": 20
}

# ===== API SERVER CONFIG =====
API_CONFIG = {
    "host": "localhost",
    "port": 3002,
    "debug": True,
    "reload": True,
    "workers": 1,
    "log_level": "info"
}

# ===== VFS CREDENTIALS =====
VFS_CONFIG = {
    "email": os.getenv("VFS_EMAIL", "me@eyupyilmaz.com"),
    "password": os.getenv("VFS_PASSWORD", "EyupM165348545?"),
    "base_url": "https://visa.vfsglobal.com",
    "timeout": 30,
    "retry_attempts": 3
}

# ===== SCRAPING CONFIG =====
SCRAPING_CONFIG = {
    "headless": True,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "page_load_timeout": 30,
    "implicit_wait": 10,
    "chrome_options": [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-web-security",
        "--allow-running-insecure-content",
        "--disable-blink-features=AutomationControlled"
    ]
}

# ===== OFFICE CONFIGS =====
OFFICE_CONFIGS = {
    "istanbul": {
        "city": "istanbul",
        "country": "turkey", 
        "visa_center_url": "https://visa.vfsglobal.com/tur/tr/usa/book-an-appointment",
        "office_name": "VFS Global Istanbul",
        "timezone": "Europe/Istanbul"
    },
    "ankara": {
        "city": "ankara", 
        "country": "turkey",
        "visa_center_url": "https://visa.vfsglobal.com/tur/tr/usa/book-an-appointment",
        "office_name": "VFS Global Ankara", 
        "timezone": "Europe/Istanbul"
    },
    "izmir": {
        "city": "izmir",
        "country": "turkey", 
        "visa_center_url": "https://visa.vfsglobal.com/tur/tr/usa/book-an-appointment",
        "office_name": "VFS Global Izmir",
        "timezone": "Europe/Istanbul"
    }
}

# ===== NOTIFICATION CONFIG =====
NOTIFICATION_CONFIG = {
    "telegram_enabled": False,  # Set to True when ready
    "telegram_bot_token": os.getenv("TELEGRAM_BOT_TOKEN", ""),
    "telegram_chat_id": os.getenv("TELEGRAM_CHAT_ID", ""),
    "email_enabled": True,
    "webhook_enabled": True,
    "webhook_url": ""
}

# ===== LOGGING CONFIG =====
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s | %(levelname)-8s | %(name)-15s | %(message)s",
    "file_handler": True,
    "console_handler": True,
    "log_dir": "./logs",
    "rotate_logs": True,
    "max_log_size": "10MB",
    "backup_count": 5
}

# ===== SECURITY CONFIG =====
SECURITY_CONFIG = {
    "cors_enabled": True,
    "cors_origins": [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:5173"
    ],
    "rate_limiting": True,
    "max_requests_per_minute": 60,
    "api_key_required": False,  # Set to True in production
    "admin_token": "vfs_admin_2026_secure_token"
}

def get_db_url():
    """Generate PostgreSQL connection URL"""
    return f"postgresql://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"

def get_current_timestamp():
    """Get current timestamp"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ===== ENVIRONMENT VALIDATION =====
def validate_config():
    """Validate critical configuration"""
    errors = []
    
    if not VFS_CONFIG["email"]:
        errors.append("VFS_EMAIL not configured")
    
    if not VFS_CONFIG["password"]:
        errors.append("VFS_PASSWORD not configured") 
        
    if not DATABASE_CONFIG["password"]:
        errors.append("DATABASE_PASSWORD not configured")
    
    return errors

if __name__ == "__main__":
    print("🔧 VFS Tracker Production Config")
    print(f"📊 Database: {DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}")
    print(f"🚀 API Server: {API_CONFIG['host']}:{API_CONFIG['port']}")
    print(f"📍 Offices: {', '.join(OFFICE_CONFIGS.keys())}")
    
    errors = validate_config()
    if errors:
        print("❌ Config Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("✅ Configuration Valid")