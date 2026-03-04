#!/usr/bin/env python3
"""
📊 VFS Production Dashboard - Real-time System Monitoring
Live dashboard for 6-hour mission critical operations
"""

import asyncio
import json
import time
import requests
import psutil
from datetime import datetime, timedelta
from pathlib import Path
import sys
import os

class VFSMonitorDashboard:
    """Real-time monitoring dashboard for VFS production system"""
    
    def __init__(self):
        self.api_port = 8001
        self.base_url = f"http://localhost:{self.api_port}"
        self.start_time = datetime.now()
        self.mission_duration = 6 * 60 * 60  # 6 hours
        
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def get_mission_status(self):
        """Get mission progress and remaining time"""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        remaining = max(0, self.mission_duration - elapsed)
        progress = min(100, (elapsed / self.mission_duration) * 100)
        
        return {
            "elapsed": elapsed,
            "remaining": remaining,
            "progress": progress,
            "estimated_end": self.start_time + timedelta(seconds=self.mission_duration)
        }
    
    def get_system_metrics(self):
        """Get current system metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Network connections on port 8001
            connections = 0
            try:
                for conn in psutil.net_connections():
                    if conn.laddr.port == self.api_port and conn.status == 'LISTEN':
                        connections += 1
            except:
                pass
            
            return {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_used_gb": memory.used / (1024**3),
                "memory_total_gb": memory.total / (1024**3),
                "disk_percent": (disk.used / disk.total) * 100,
                "disk_free_gb": disk.free / (1024**3),
                "api_connections": connections
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_api_status(self):
        """Get API server status and response time"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/health", timeout=5)
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "🟢 HEALTHY",
                    "response_time": response_time,
                    "details": data
                }
            else:
                return {
                    "status": f"🟡 HTTP {response.status_code}",
                    "response_time": response_time,
                    "details": None
                }
        except Exception as e:
            return {
                "status": "🔴 ERROR",
                "response_time": None,
                "error": str(e)
            }
    
    def get_active_scans(self):
        """Get active VFS scans"""
        try:
            response = requests.get(f"{self.base_url}/appointments/list", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get("active_scans", [])
            return []
        except:
            return []
    
    def get_log_stats(self):
        """Get logging statistics"""
        try:
            response = requests.get(f"{self.base_url}/logs/stats", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get("stats", {})
            return {}
        except:
            return {}
    
    def get_process_info(self):
        """Get VFS process information"""
        try:
            vfs_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent', 'create_time']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if any(keyword in cmdline.lower() for keyword in ['vfs', 'uvicorn', 'api_server', 'production_monitor']):
                        create_time = datetime.fromtimestamp(proc.info['create_time'])
                        uptime = (datetime.now() - create_time).total_seconds()
                        
                        vfs_processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "cmdline": cmdline[:60] + "..." if len(cmdline) > 60 else cmdline,
                            "cpu_percent": proc.info['cpu_percent'],
                            "memory_percent": proc.info['memory_percent'],
                            "uptime_seconds": uptime
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return vfs_processes
        except Exception as e:
            return [{"error": str(e)}]
    
    def format_time_duration(self, seconds):
        """Format time duration in human readable format"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds//60)}m {int(seconds%60)}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def format_bytes(self, bytes_val):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024.0:
                return f"{bytes_val:.1f} {unit}"
            bytes_val /= 1024.0
        return f"{bytes_val:.1f} PB"
    
    def render_dashboard(self):
        """Render the complete dashboard"""
        self.clear_screen()
        
        # Header
        print("=" * 80)
        print("🚀 VFS PRODUCTION MONITOR - MISSION CRITICAL 6-HOUR OPERATION")
        print("=" * 80)
        print(f"⏰ Current Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        
        # Mission Status
        mission = self.get_mission_status()
        print(f"\n📋 MISSION STATUS:")
        print(f"   Progress: [{('█' * int(mission['progress'] // 5)).ljust(20, '░')}] {mission['progress']:.1f}%")
        print(f"   Elapsed:  {self.format_time_duration(mission['elapsed'])}")
        print(f"   Remaining: {self.format_time_duration(mission['remaining'])}")
        print(f"   Est. End: {mission['estimated_end'].strftime('%H:%M:%S')}")
        
        # API Server Status
        api_status = self.get_api_status()
        print(f"\n🌐 API SERVER STATUS:")
        print(f"   Status: {api_status['status']}")
        if api_status['response_time']:
            print(f"   Response Time: {api_status['response_time']:.3f}s")
        if api_status.get('error'):
            print(f"   Error: {api_status['error']}")
        
        # System Metrics
        metrics = self.get_system_metrics()
        if 'error' not in metrics:
            print(f"\n💻 SYSTEM RESOURCES:")
            print(f"   CPU Usage:    {metrics['cpu_percent']:5.1f}% {'🟢' if metrics['cpu_percent'] < 70 else '🟡' if metrics['cpu_percent'] < 90 else '🔴'}")
            print(f"   Memory Usage: {metrics['memory_percent']:5.1f}% ({metrics['memory_used_gb']:.1f}GB / {metrics['memory_total_gb']:.1f}GB) {'🟢' if metrics['memory_percent'] < 70 else '🟡' if metrics['memory_percent'] < 90 else '🔴'}")
            print(f"   Disk Usage:   {metrics['disk_percent']:5.1f}% (Free: {metrics['disk_free_gb']:.1f}GB) {'🟢' if metrics['disk_free_gb'] > 5 else '🟡' if metrics['disk_free_gb'] > 1 else '🔴'}")
            print(f"   API Conns:    {metrics['api_connections']}")
        
        # Active VFS Scans
        scans = self.get_active_scans()
        print(f"\n🔍 ACTIVE VFS SCANS: ({len(scans)})")
        if scans:
            for scan in scans[:5]:  # Show max 5 scans
                last_check = datetime.fromisoformat(scan['last_check'].replace('Z', '+00:00'))
                time_ago = (datetime.now() - last_check.replace(tzinfo=None)).total_seconds()
                print(f"   📍 {scan['city'].upper()}: {scan['status'].upper()} | Checks: {scan['total_checks']} | Found: {scan['appointments_found']} | Last: {int(time_ago)}s ago")
        else:
            print("   No active scans")
        
        # Process Information
        processes = self.get_process_info()
        print(f"\n⚙️ VFS PROCESSES: ({len(processes)})")
        for proc in processes[:8]:  # Show max 8 processes
            if 'error' not in proc:
                print(f"   PID {proc['pid']:6} | {proc['name']:12} | CPU: {proc['cpu_percent']:5.1f}% | MEM: {proc['memory_percent']:5.1f}% | UP: {self.format_time_duration(proc['uptime_seconds'])}")
                print(f"   └─ {proc['cmdline']}")
        
        # Log Statistics
        log_stats = self.get_log_stats()
        if log_stats:
            print(f"\n📋 LOGGING STATS:")
            print(f"   Total Logs: {log_stats.get('total_logs', 'N/A')}")
            print(f"   Errors: {log_stats.get('error_count', 'N/A')}")
            print(f"   API Requests: {log_stats.get('api_requests', 'N/A')}")
            if 'latest_logs' in log_stats:
                print(f"   Latest Log: {log_stats['latest_logs'][-1] if log_stats['latest_logs'] else 'None'}")
        
        print(f"\n{'='*80}")
        print(f"🔄 Auto-refresh every 10 seconds | Press Ctrl+C to exit")
        print(f"{'='*80}")
    
    async def run_dashboard(self):
        """Run the dashboard with continuous updates"""
        print("🚀 Starting VFS Production Dashboard...")
        print("Connecting to production systems...")
        await asyncio.sleep(2)
        
        try:
            while True:
                self.render_dashboard()
                await asyncio.sleep(10)  # Update every 10 seconds
        except KeyboardInterrupt:
            print("\n\n🛑 Dashboard stopped by user")
        except Exception as e:
            print(f"\n\n❌ Dashboard error: {e}")

def main():
    """Main entry point"""
    dashboard = VFSMonitorDashboard()
    asyncio.run(dashboard.run_dashboard())

if __name__ == "__main__":
    main()