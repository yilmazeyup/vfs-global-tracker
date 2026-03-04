#!/usr/bin/env python3
"""
📋 VFS Global Logging System
Production-ready logging with structured logs, file rotation, and error tracking
"""

import logging
import logging.handlers
import json
import sys
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import traceback

class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add extra fields if available
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        
        if hasattr(record, 'city'):
            log_entry['city'] = record.city
            
        if hasattr(record, 'user_email'):
            log_entry['user_email'] = record.user_email
        
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)

class VFSLogger:
    """VFS Global centralized logging system"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Configure root logger
        self.setup_logging()
        
        # Get loggers
        self.main_logger = logging.getLogger("vfs.main")
        self.api_logger = logging.getLogger("vfs.api")
        self.scanner_logger = logging.getLogger("vfs.scanner")
        self.notification_logger = logging.getLogger("vfs.notification")
        self.error_logger = logging.getLogger("vfs.error")
        
    def setup_logging(self):
        """Setup logging configuration"""
        
        # Root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # Clear existing handlers
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # Console handler with colored output
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-15s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # Main log file (rotating)
        main_file = self.log_dir / "vfs_main.log"
        main_handler = logging.handlers.RotatingFileHandler(
            main_file, maxBytes=50*1024*1024, backupCount=5
        )
        main_handler.setLevel(logging.INFO)
        main_handler.setFormatter(JSONFormatter())
        root_logger.addHandler(main_handler)
        
        # Error log file (rotating)
        error_file = self.log_dir / "vfs_errors.log"
        error_handler = logging.handlers.RotatingFileHandler(
            error_file, maxBytes=10*1024*1024, backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(JSONFormatter())
        root_logger.addHandler(error_handler)
        
        # Daily log file
        daily_file = self.log_dir / f"vfs_{datetime.now().strftime('%Y_%m_%d')}.log"
        daily_handler = logging.FileHandler(daily_file)
        daily_handler.setLevel(logging.INFO)
        daily_handler.setFormatter(JSONFormatter())
        root_logger.addHandler(daily_handler)
    
    def log_api_request(self, method: str, endpoint: str, status_code: int, 
                       duration: float, request_data: Optional[Dict] = None):
        """Log API request"""
        
        extra = {
            'request_id': f"api_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        }
        
        self.api_logger.info(
            f"API {method} {endpoint} -> {status_code} ({duration:.2f}s)",
            extra=extra
        )
    
    def log_scan_started(self, city: str, user_email: str, request_id: str):
        """Log scan started"""
        
        extra = {
            'request_id': request_id,
            'city': city,
            'user_email': user_email
        }
        
        self.scanner_logger.info(
            f"VFS scan started for {city}",
            extra=extra
        )
    
    def log_scan_check(self, request_id: str, city: str, check_number: int, 
                      appointments_found: int = 0):
        """Log scan check"""
        
        extra = {
            'request_id': request_id,
            'city': city
        }
        
        if appointments_found > 0:
            self.scanner_logger.warning(
                f"APPOINTMENTS FOUND! {appointments_found} appointments in {city} (check #{check_number})",
                extra=extra
            )
        else:
            self.scanner_logger.info(
                f"Scan check #{check_number} completed for {city} - no appointments",
                extra=extra
            )
    
    def log_notification_sent(self, notification_type: str, recipient: str, 
                            message: str, success: bool, request_id: str = None):
        """Log notification sent"""
        
        extra = {}
        if request_id:
            extra['request_id'] = request_id
        
        level = logging.INFO if success else logging.ERROR
        status = "sent successfully" if success else "failed"
        
        self.notification_logger.log(
            level,
            f"{notification_type} notification {status} to {recipient}",
            extra=extra
        )
    
    def log_error(self, error: Exception, context: str, request_id: str = None, 
                 additional_data: Optional[Dict] = None):
        """Log error with full traceback"""
        
        extra = {'context': context}
        if request_id:
            extra['request_id'] = request_id
        if additional_data:
            extra.update(additional_data)
        
        self.error_logger.error(
            f"ERROR in {context}: {str(error)}",
            extra=extra,
            exc_info=True
        )
    
    def log_system_event(self, event: str, level: str = "INFO", 
                        additional_data: Optional[Dict] = None):
        """Log system events"""
        
        extra = additional_data or {}
        log_level = getattr(logging, level.upper(), logging.INFO)
        
        self.main_logger.log(log_level, f"SYSTEM: {event}", extra=extra)
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        
        stats = {
            'total_log_files': len(list(self.log_dir.glob("*.log"))),
            'log_directory_size': sum(f.stat().st_size for f in self.log_dir.glob("*.log")),
            'latest_logs': [],
            'error_count_today': 0
        }
        
        # Get latest log entries
        today_log = self.log_dir / f"vfs_{datetime.now().strftime('%Y_%m_%d')}.log"
        
        if today_log.exists():
            try:
                with open(today_log, 'r') as f:
                    lines = f.readlines()[-10:]  # Last 10 lines
                    
                for line in lines:
                    try:
                        log_entry = json.loads(line.strip())
                        stats['latest_logs'].append(log_entry)
                        
                        if log_entry['level'] == 'ERROR':
                            stats['error_count_today'] += 1
                            
                    except json.JSONDecodeError:
                        continue
                        
            except Exception as e:
                print(f"Error reading log stats: {e}")
        
        return stats

# Global logger instance
vfs_logger = VFSLogger()

# Export main loggers for easy use
main_logger = vfs_logger.main_logger
api_logger = vfs_logger.api_logger
scanner_logger = vfs_logger.scanner_logger
notification_logger = vfs_logger.notification_logger
error_logger = vfs_logger.error_logger

# Convenience functions
def log_api_request(method: str, endpoint: str, status_code: int, duration: float):
    vfs_logger.log_api_request(method, endpoint, status_code, duration)

def log_scan_started(city: str, user_email: str, request_id: str):
    vfs_logger.log_scan_started(city, user_email, request_id)

def log_scan_check(request_id: str, city: str, check_number: int, appointments_found: int = 0):
    vfs_logger.log_scan_check(request_id, city, check_number, appointments_found)

def log_notification_sent(notification_type: str, recipient: str, message: str, 
                         success: bool, request_id: str = None):
    vfs_logger.log_notification_sent(notification_type, recipient, message, success, request_id)

def log_error(error: Exception, context: str, request_id: str = None, additional_data: dict = None):
    vfs_logger.log_error(error, context, request_id, additional_data)

def log_system_event(event: str, level: str = "INFO", additional_data: dict = None):
    vfs_logger.log_system_event(event, level, additional_data)

# Test function
def test_logging_system():
    """Test logging system"""
    
    print("🧪 Testing VFS Logging System...")
    
    # Test different log levels
    main_logger.info("System startup test")
    main_logger.warning("Test warning message")
    
    # Test error logging
    try:
        raise ValueError("Test error for logging")
    except Exception as e:
        log_error(e, "test_logging_system", "test_request_123")
    
    # Test specialized logging
    log_scan_started("Ankara", "test@example.com", "test_123")
    log_scan_check("test_123", "Ankara", 1, 0)
    log_notification_sent("telegram", "test_user", "Test message", True, "test_123")
    
    # Get stats
    stats = vfs_logger.get_log_stats()
    print(f"✅ Logging system test completed")
    print(f"📊 Log files: {stats['total_log_files']}")
    print(f"💾 Total size: {stats['log_directory_size']} bytes")
    print(f"❌ Errors today: {stats['error_count_today']}")

if __name__ == "__main__":
    test_logging_system()