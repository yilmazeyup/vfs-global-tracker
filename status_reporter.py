#!/usr/bin/env python3
"""
📊 VFS Status Reporter - Production System Status Generator
Comprehensive status reporting for 6-hour mission critical operations
"""

import requests
import psutil
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import sys

class StatusReporter:
    """Generate comprehensive status reports"""
    
    def __init__(self):
        self.api_port = 8001
        self.base_url = f"http://localhost:{self.api_port}"
        self.start_time = datetime.now()
        self.mission_duration = 6 * 60 * 60  # 6 hours
        
    def get_mission_progress(self):
        """Calculate mission progress"""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        remaining = max(0, self.mission_duration - elapsed)
        progress = min(100, (elapsed / self.mission_duration) * 100)
        
        return {
            "elapsed_hours": elapsed / 3600,
            "remaining_hours": remaining / 3600,
            "progress_percent": progress,
            "status": "IN_PROGRESS" if remaining > 0 else "COMPLETED"
        }
    
    def get_system_status(self):
        """Get comprehensive system status"""
        try:
            # System resources
            cpu = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # API status
            api_status = self._check_api_health()
            
            # Process information
            processes = self._get_vfs_processes()
            
            # Active scans
            active_scans = self._get_active_scans()
            
            return {
                "system_resources": {
                    "cpu_percent": cpu,
                    "memory_percent": memory.percent,
                    "memory_used_gb": round(memory.used / (1024**3), 2),
                    "memory_total_gb": round(memory.total / (1024**3), 2),
                    "disk_percent": round((disk.used / disk.total) * 100, 1),
                    "disk_free_gb": round(disk.free / (1024**3), 2)
                },
                "api_server": api_status,
                "processes": processes,
                "active_scans": active_scans,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _check_api_health(self):
        """Check API server health"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/health", timeout=5)
            response_time = time.time() - start_time
            
            return {
                "status": "HEALTHY" if response.status_code == 200 else "UNHEALTHY",
                "response_time": round(response_time, 3),
                "status_code": response.status_code
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e)
            }
    
    def _get_vfs_processes(self):
        """Get VFS-related processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if any(keyword in cmdline.lower() for keyword in ['vfs', 'uvicorn', 'api_server', 'production_monitor']):
                        processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "cpu_percent": proc.info['cpu_percent'],
                            "memory_percent": proc.info['memory_percent']
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return processes
        except Exception as e:
            return [{"error": str(e)}]
    
    def _get_active_scans(self):
        """Get active VFS scans"""
        try:
            response = requests.get(f"{self.base_url}/appointments/list", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return {
                    "count": data.get("count", 0),
                    "scans": data.get("active_scans", [])[:5]  # Limit to 5 for brevity
                }
            return {"count": 0, "scans": []}
        except:
            return {"count": 0, "scans": [], "error": "Could not retrieve"}
    
    def generate_text_report(self):
        """Generate human-readable text report"""
        mission = self.get_mission_progress()
        status = self.get_system_status()
        
        report = []
        report.append("=" * 80)
        report.append("🚀 VFS PRODUCTION SYSTEM STATUS REPORT")
        report.append("=" * 80)
        report.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        report.append("")
        
        # Mission Status
        report.append("📋 MISSION STATUS:")
        report.append(f"   Progress: {mission['progress_percent']:.1f}%")
        report.append(f"   Elapsed:  {mission['elapsed_hours']:.2f} hours")
        report.append(f"   Remaining: {mission['remaining_hours']:.2f} hours")
        report.append(f"   Status: {mission['status']}")
        report.append("")
        
        # System Resources
        if 'system_resources' in status:
            res = status['system_resources']
            report.append("💻 SYSTEM RESOURCES:")
            report.append(f"   CPU Usage:    {res['cpu_percent']:5.1f}%")
            report.append(f"   Memory Usage: {res['memory_percent']:5.1f}% ({res['memory_used_gb']:.1f}GB / {res['memory_total_gb']:.1f}GB)")
            report.append(f"   Disk Usage:   {res['disk_percent']:5.1f}% (Free: {res['disk_free_gb']:.1f}GB)")
            report.append("")
        
        # API Server
        if 'api_server' in status:
            api = status['api_server']
            report.append("🌐 API SERVER:")
            report.append(f"   Status: {api.get('status', 'UNKNOWN')}")
            if 'response_time' in api:
                report.append(f"   Response Time: {api['response_time']}s")
            if 'error' in api:
                report.append(f"   Error: {api['error']}")
            report.append("")
        
        # Active Scans
        if 'active_scans' in status:
            scans = status['active_scans']
            report.append(f"🔍 ACTIVE SCANS: {scans['count']}")
            for scan in scans.get('scans', []):
                report.append(f"   📍 {scan['city'].upper()}: {scan['status'].upper()} | Checks: {scan['total_checks']} | Found: {scan['appointments_found']}")
            report.append("")
        
        # Processes
        if 'processes' in status:
            processes = status['processes']
            report.append(f"⚙️ VFS PROCESSES: {len(processes)}")
            for proc in processes:
                if 'error' not in proc:
                    report.append(f"   PID {proc['pid']:6} | {proc['name']:15} | CPU: {proc['cpu_percent']:5.1f}% | MEM: {proc['memory_percent']:5.1f}%")
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_json_report(self):
        """Generate JSON report"""
        mission = self.get_mission_progress()
        status = self.get_system_status()
        
        return json.dumps({
            "mission": mission,
            "system": status,
            "generated_at": datetime.now().isoformat()
        }, indent=2)
    
    def save_report(self, format_type="text"):
        """Save report to file"""
        reports_dir = Path("logs/reports")
        reports_dir.mkdir(exist_ok=True, parents=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format_type == "json":
            filename = reports_dir / f"status_report_{timestamp}.json"
            content = self.generate_json_report()
        else:
            filename = reports_dir / f"status_report_{timestamp}.txt"
            content = self.generate_text_report()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filename

def main():
    """Command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description="VFS Status Reporter")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument("--save", action="store_true", help="Save report to file")
    parser.add_argument("--quiet", action="store_true", help="No console output")
    
    args = parser.parse_args()
    
    reporter = StatusReporter()
    
    if args.format == "json":
        report = reporter.generate_json_report()
    else:
        report = reporter.generate_text_report()
    
    if args.save:
        filename = reporter.save_report(args.format)
        if not args.quiet:
            print(f"Report saved to: {filename}")
    
    if not args.quiet:
        print(report)

if __name__ == "__main__":
    main()