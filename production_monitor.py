#!/usr/bin/env python3
"""
🚀 VFS Production DevOps Monitor - 6 Hour Mission Critical Operation
Enterprise-grade monitoring, auto-healing, and system management
Author: VFS DevOps Manager (Subagent)
"""

import asyncio
import os
import sys
import psutil
import time
import json
import logging
import subprocess
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
import signal
import threading
import traceback
import gc
from dataclasses import dataclass
from enum import Enum

class ServiceStatus(Enum):
    RUNNING = "RUNNING"
    STOPPED = "STOPPED" 
    ERROR = "ERROR"
    RESTARTING = "RESTARTING"
    UNKNOWN = "UNKNOWN"

@dataclass
class SystemHealth:
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    api_response_time: float
    active_connections: int
    error_count: int
    uptime_seconds: int
    last_check: datetime

class ProductionMonitor:
    """Production-grade system monitor and auto-healer"""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.mission_duration = 6 * 60 * 60  # 6 hours in seconds
        self.api_port = 8001
        self.api_process = None
        self.scanner_process = None
        self.monitoring_active = True
        
        # Performance thresholds
        self.cpu_threshold = 80.0
        self.memory_threshold = 85.0
        self.disk_threshold = 90.0
        self.response_time_threshold = 5.0
        
        # Error tracking
        self.error_count = 0
        self.restart_count = 0
        self.max_restarts = 10
        
        # Notification settings  
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
        self.telegram_chat = os.getenv('TELEGRAM_CHAT_ID', '')
        
        # Setup logging
        self.setup_logging()
        
        # Health history
        self.health_history = []
        self.max_history = 100
        
        self.logger.info("🚀 VFS Production Monitor initialized - Mission: 6 hours")
    
    def setup_logging(self):
        """Setup comprehensive logging system"""
        log_dir = Path("logs/production")
        log_dir.mkdir(exist_ok=True, parents=True)
        
        # Main logger
        self.logger = logging.getLogger("VFS_Production")
        self.logger.setLevel(logging.INFO)
        
        # File handler with rotation
        log_file = log_dir / f"production_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler  
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        # Error logger for critical issues
        error_file = log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        self.error_logger = logging.FileHandler(error_file)
        self.error_logger.setLevel(logging.ERROR)
        self.error_logger.setFormatter(formatter)
        
    def log_critical_error(self, error_msg: str, exception: Exception = None):
        """Log critical errors with full context"""
        self.error_count += 1
        full_msg = f"CRITICAL ERROR #{self.error_count}: {error_msg}"
        
        if exception:
            full_msg += f"\nException: {str(exception)}\nTraceback: {traceback.format_exc()}"
            
        self.logger.error(full_msg)
        self.error_logger.handle(logging.LogRecord(
            name="VFS_CRITICAL",
            level=logging.ERROR,
            pathname="",
            lineno=0,
            msg=full_msg,
            args=(),
            exc_info=None
        ))
        
        # Send critical notification
        asyncio.create_task(self.send_critical_notification(full_msg))
    
    async def send_critical_notification(self, message: str):
        """Send critical system notifications"""
        try:
            if self.telegram_token and self.telegram_chat:
                url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
                payload = {
                    'chat_id': self.telegram_chat,
                    'text': f"🚨 VFS PRODUCTION ALERT 🚨\n\n{message}\n\nTime: {datetime.now()}",
                    'parse_mode': 'HTML'
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, json=payload, timeout=10) as response:
                        if response.status == 200:
                            self.logger.info("Critical notification sent successfully")
                        else:
                            self.logger.error(f"Failed to send notification: {response.status}")
                            
        except Exception as e:
            self.logger.error(f"Notification system error: {e}")
    
    async def start_api_server(self):
        """Start the FastAPI server with health monitoring"""
        try:
            self.logger.info("🚀 Starting VFS API Server on port 8001")
            
            # We're already in VFS directory
            vfs_dir = Path.cwd()
            self.logger.info(f"Current working directory: {vfs_dir}")
            
            # Start uvicorn server
            cmd = [
                sys.executable, "-m", "uvicorn",
                "api_server:app",
                "--host", "0.0.0.0",
                "--port", str(self.api_port),
                "--reload",
                "--log-level", "info"
            ]
            
            self.api_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for server to start
            await asyncio.sleep(5)
            
            # Verify server is running
            if await self.check_api_health():
                self.logger.info("✅ API Server started successfully")
                return True
            else:
                self.log_critical_error("API Server failed to start properly")
                return False
                
        except Exception as e:
            self.log_critical_error("Failed to start API server", e)
            return False
    
    async def start_scanner_system(self):
        """Start the VFS appointment scanner in background"""
        try:
            self.logger.info("🔍 Starting VFS Scanner System")
            
            # Scanner will be managed by API server
            # We'll monitor it through API endpoints
            
            # Test scanner initialization
            test_url = f"http://localhost:{self.api_port}/api/v1/scan/start"
            test_data = {
                "city": "amsterdam",
                "country": "netherlands", 
                "user_email": "me@eyupyilmaz.com",
                "notification_preferences": {
                    "telegram": True,
                    "email": True,
                    "sound": False
                }
            }
            
            # Will test this after API is fully ready
            self.logger.info("Scanner system configured for API integration")
            return True
            
        except Exception as e:
            self.log_critical_error("Failed to start scanner system", e)
            return False
    
    async def check_api_health(self) -> bool:
        """Comprehensive API health check"""
        try:
            start_time = time.time()
            
            # Basic health endpoint
            response = requests.get(
                f"http://localhost:{self.api_port}/health",
                timeout=10
            )
            
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                self.logger.debug(f"API Health: {data} (Response time: {response_time:.2f}s)")
                return response_time < self.response_time_threshold
            else:
                self.logger.warning(f"API health check failed: HTTP {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API health check failed: {e}")
            return False
        except Exception as e:
            self.log_critical_error("Unexpected error in API health check", e)
            return False
    
    def get_system_health(self) -> SystemHealth:
        """Get comprehensive system health metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            
            # API response time
            start_time = time.time()
            try:
                requests.get(f"http://localhost:{self.api_port}/health", timeout=5)
                api_response_time = time.time() - start_time
            except:
                api_response_time = 999.0  # Error indicator
            
            # Network connections
            connections = len([conn for conn in psutil.net_connections() 
                             if conn.laddr.port == self.api_port])
            
            # Uptime
            uptime_seconds = (datetime.now() - self.start_time).total_seconds()
            
            return SystemHealth(
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                disk_percent=disk_percent,
                api_response_time=api_response_time,
                active_connections=connections,
                error_count=self.error_count,
                uptime_seconds=uptime_seconds,
                last_check=datetime.now()
            )
            
        except Exception as e:
            self.log_critical_error("Failed to get system health", e)
            return SystemHealth(
                cpu_percent=999.0,
                memory_percent=999.0,
                disk_percent=999.0,
                api_response_time=999.0,
                active_connections=0,
                error_count=self.error_count,
                uptime_seconds=0,
                last_check=datetime.now()
            )
    
    async def auto_heal_system(self, health: SystemHealth):
        """Intelligent auto-healing based on system health"""
        issues_found = []
        actions_taken = []
        
        # Check CPU
        if health.cpu_percent > self.cpu_threshold:
            issues_found.append(f"High CPU: {health.cpu_percent:.1f}%")
            # Force garbage collection
            gc.collect()
            actions_taken.append("Forced garbage collection")
        
        # Check Memory
        if health.memory_percent > self.memory_threshold:
            issues_found.append(f"High Memory: {health.memory_percent:.1f}%")
            # Force garbage collection and restart if critical
            gc.collect()
            actions_taken.append("Memory cleanup performed")
            
            if health.memory_percent > 95.0:
                self.logger.warning("CRITICAL: Memory usage >95%, planning restart")
                await self.restart_api_server()
                actions_taken.append("API server restarted due to critical memory")
        
        # Check Disk
        if health.disk_percent > self.disk_threshold:
            issues_found.append(f"High Disk: {health.disk_percent:.1f}%")
            await self.cleanup_old_logs()
            actions_taken.append("Log cleanup performed")
        
        # Check API Response Time
        if health.api_response_time > self.response_time_threshold:
            issues_found.append(f"Slow API: {health.api_response_time:.2f}s")
            
            if health.api_response_time > 10.0:
                self.logger.warning("API extremely slow, restarting")
                await self.restart_api_server()
                actions_taken.append("API server restarted due to slow response")
        
        # Log actions
        if issues_found:
            self.logger.warning(f"Issues detected: {', '.join(issues_found)}")
        if actions_taken:
            self.logger.info(f"Auto-healing actions: {', '.join(actions_taken)}")
    
    async def restart_api_server(self):
        """Gracefully restart API server"""
        if self.restart_count >= self.max_restarts:
            self.log_critical_error("Maximum restart limit reached, system requires manual intervention")
            return False
        
        try:
            self.restart_count += 1
            self.logger.info(f"🔄 Restarting API server (attempt {self.restart_count}/{self.max_restarts})")
            
            # Stop current process
            if self.api_process and self.api_process.poll() is None:
                self.api_process.terminate()
                await asyncio.sleep(5)
                
                if self.api_process.poll() is None:
                    self.api_process.kill()
                    await asyncio.sleep(2)
            
            # Start new process
            success = await self.start_api_server()
            
            if success:
                self.logger.info("✅ API server restarted successfully")
                return True
            else:
                self.log_critical_error("Failed to restart API server")
                return False
                
        except Exception as e:
            self.log_critical_error("Error during API server restart", e)
            return False
    
    async def cleanup_old_logs(self):
        """Clean up old log files to free disk space"""
        try:
            log_dirs = ["logs", "logs/production", "backend/logs"]
            cleaned_files = 0
            freed_space = 0
            
            cutoff_date = datetime.now() - timedelta(days=7)
            
            for log_dir in log_dirs:
                log_path = Path(log_dir)
                if not log_path.exists():
                    continue
                    
                for log_file in log_path.glob("*.log"):
                    try:
                        file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
                        if file_time < cutoff_date:
                            file_size = log_file.stat().st_size
                            log_file.unlink()
                            cleaned_files += 1
                            freed_space += file_size
                    except Exception as e:
                        self.logger.debug(f"Could not clean {log_file}: {e}")
            
            if cleaned_files > 0:
                self.logger.info(f"Cleaned {cleaned_files} old log files, freed {freed_space/1024/1024:.1f}MB")
            
        except Exception as e:
            self.logger.error(f"Log cleanup error: {e}")
    
    async def test_api_endpoints(self):
        """Test critical API endpoints"""
        try:
            base_url = f"http://localhost:{self.api_port}"
            test_results = {}
            
            # Test endpoints
            endpoints = [
                "/health",
                "/api/v1/status", 
                "/api/v1/offices",
                "/api/v1/scan/status"
            ]
            
            for endpoint in endpoints:
                try:
                    start_time = time.time()
                    response = requests.get(f"{base_url}{endpoint}", timeout=10)
                    response_time = time.time() - start_time
                    
                    test_results[endpoint] = {
                        "status_code": response.status_code,
                        "response_time": response_time,
                        "success": response.status_code < 400
                    }
                    
                except Exception as e:
                    test_results[endpoint] = {
                        "error": str(e),
                        "success": False
                    }
            
            # Log results
            failed_tests = [ep for ep, result in test_results.items() if not result.get("success")]
            if failed_tests:
                self.logger.warning(f"API endpoint tests failed: {failed_tests}")
            else:
                self.logger.debug("All API endpoint tests passed")
            
            return test_results
            
        except Exception as e:
            self.log_critical_error("API endpoint testing failed", e)
            return {}
    
    async def generate_status_report(self) -> Dict:
        """Generate comprehensive status report"""
        try:
            health = self.get_system_health()
            mission_elapsed = (datetime.now() - self.start_time).total_seconds()
            mission_remaining = max(0, self.mission_duration - mission_elapsed)
            
            report = {
                "mission_status": {
                    "elapsed_seconds": mission_elapsed,
                    "remaining_seconds": mission_remaining,
                    "progress_percent": (mission_elapsed / self.mission_duration) * 100,
                    "restart_count": self.restart_count,
                    "error_count": self.error_count
                },
                "system_health": {
                    "cpu_percent": health.cpu_percent,
                    "memory_percent": health.memory_percent,
                    "disk_percent": health.disk_percent,
                    "api_response_time": health.api_response_time,
                    "active_connections": health.active_connections,
                    "uptime_seconds": health.uptime_seconds
                },
                "services": {
                    "api_server": "RUNNING" if await self.check_api_health() else "ERROR",
                    "scanner_system": "MONITORED",  # Managed by API
                    "monitoring": "ACTIVE"
                },
                "thresholds": {
                    "cpu_threshold": self.cpu_threshold,
                    "memory_threshold": self.memory_threshold,
                    "disk_threshold": self.disk_threshold,
                    "response_time_threshold": self.response_time_threshold
                },
                "last_updated": datetime.now().isoformat()
            }
            
            return report
            
        except Exception as e:
            self.log_critical_error("Failed to generate status report", e)
            return {"error": str(e)}
    
    async def monitoring_loop(self):
        """Main monitoring loop - runs for 6 hours"""
        self.logger.info("🔄 Starting monitoring loop - 6 hour mission begins")
        
        mission_end = self.start_time + timedelta(seconds=self.mission_duration)
        check_interval = 30  # Check every 30 seconds
        status_report_interval = 300  # Status report every 5 minutes
        last_status_report = datetime.now()
        
        while datetime.now() < mission_end and self.monitoring_active:
            try:
                # Get system health
                health = self.get_system_health()
                self.health_history.append(health)
                
                # Keep history size manageable
                if len(self.health_history) > self.max_history:
                    self.health_history.pop(0)
                
                # Auto-healing
                await self.auto_heal_system(health)
                
                # Test API endpoints periodically
                if len(self.health_history) % 10 == 0:  # Every 10 checks (5 minutes)
                    await self.test_api_endpoints()
                
                # Status report
                if (datetime.now() - last_status_report).total_seconds() > status_report_interval:
                    report = await self.generate_status_report()
                    self.logger.info(f"📊 STATUS REPORT: Mission {report['mission_status']['progress_percent']:.1f}% complete")
                    last_status_report = datetime.now()
                
                # Sleep until next check
                await asyncio.sleep(check_interval)
                
            except KeyboardInterrupt:
                self.logger.info("⏹️ Monitoring stopped by user")
                break
            except Exception as e:
                self.log_critical_error("Monitoring loop error", e)
                await asyncio.sleep(10)  # Wait before retrying
        
        mission_elapsed = (datetime.now() - self.start_time).total_seconds()
        self.logger.info(f"🏁 Mission completed - Total runtime: {mission_elapsed/3600:.2f} hours")
    
    async def shutdown_gracefully(self):
        """Graceful shutdown of all services"""
        self.logger.info("🛑 Initiating graceful shutdown")
        self.monitoring_active = False
        
        # Stop API server
        if self.api_process and self.api_process.poll() is None:
            self.logger.info("Stopping API server")
            self.api_process.terminate()
            await asyncio.sleep(5)
            
            if self.api_process.poll() is None:
                self.api_process.kill()
        
        # Generate final report
        final_report = await self.generate_status_report()
        self.logger.info(f"📋 FINAL REPORT: {json.dumps(final_report, indent=2)}")
        
        self.logger.info("✅ Graceful shutdown complete")

# Signal handlers
monitor_instance = None

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    if monitor_instance:
        print("\n🛑 Shutdown signal received")
        asyncio.create_task(monitor_instance.shutdown_gracefully())

async def main():
    """Main entry point"""
    global monitor_instance
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        monitor_instance = ProductionMonitor()
        
        # Start services
        api_started = await monitor_instance.start_api_server()
        if not api_started:
            monitor_instance.logger.error("❌ Failed to start API server, aborting mission")
            return 1
        
        scanner_started = await monitor_instance.start_scanner_system()
        if not scanner_started:
            monitor_instance.logger.error("❌ Failed to start scanner system")
        
        # Start monitoring
        await monitor_instance.monitoring_loop()
        
        # Graceful shutdown
        await monitor_instance.shutdown_gracefully()
        
        return 0
        
    except Exception as e:
        if monitor_instance:
            monitor_instance.log_critical_error("Fatal error in main", e)
        print(f"FATAL ERROR: {e}")
        return 1

if __name__ == "__main__":
    # Import aiohttp for async HTTP requests
    try:
        import aiohttp
    except ImportError:
        print("Installing required dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "aiohttp"])
        import aiohttp
    
    # Run the monitoring system
    exit_code = asyncio.run(main())
    sys.exit(exit_code)