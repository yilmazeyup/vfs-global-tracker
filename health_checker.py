#!/usr/bin/env python3
"""
🏥 VFS System Health Checker - Real-time diagnostics and repair
Standalone health monitoring and system recovery utilities
"""

import asyncio
import requests
import psutil
import subprocess
import json
import time
from datetime import datetime
from pathlib import Path
import sys
import os

class HealthChecker:
    """Comprehensive health checking and system diagnostics"""
    
    def __init__(self):
        self.api_port = 8001
        self.base_url = f"http://localhost:{self.api_port}"
        self.vfs_dir = Path.cwd() / "vfs_global_randevu_sistemi"
        
    def check_python_environment(self) -> dict:
        """Check Python environment and dependencies"""
        try:
            result = {
                "python_version": sys.version,
                "python_executable": sys.executable,
                "current_directory": str(Path.cwd()),
                "vfs_directory_exists": self.vfs_dir.exists(),
                "required_packages": {}
            }
            
            # Check required packages
            required_packages = [
                "fastapi", "uvicorn", "requests", "psutil", 
                "aiohttp", "selenium", "pydantic", "python-dotenv"
            ]
            
            for package in required_packages:
                try:
                    __import__(package)
                    result["required_packages"][package] = "✅ Installed"
                except ImportError:
                    result["required_packages"][package] = "❌ Missing"
            
            return result
            
        except Exception as e:
            return {"error": str(e)}
    
    def check_system_resources(self) -> dict:
        """Check system resource utilization"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # Memory
            memory = psutil.virtual_memory()
            memory_gb = memory.total / (1024**3)
            memory_available_gb = memory.available / (1024**3)
            
            # Disk
            disk = psutil.disk_usage('/')
            disk_total_gb = disk.total / (1024**3)
            disk_free_gb = disk.free / (1024**3)
            
            # Network
            net_io = psutil.net_io_counters()
            
            return {
                "cpu": {
                    "percent": cpu_percent,
                    "count": cpu_count,
                    "status": "🟢 Normal" if cpu_percent < 70 else "🟡 High" if cpu_percent < 90 else "🔴 Critical"
                },
                "memory": {
                    "total_gb": round(memory_gb, 2),
                    "used_percent": memory.percent,
                    "available_gb": round(memory_available_gb, 2),
                    "status": "🟢 Normal" if memory.percent < 70 else "🟡 High" if memory.percent < 90 else "🔴 Critical"
                },
                "disk": {
                    "total_gb": round(disk_total_gb, 2),
                    "used_percent": round((disk.used / disk.total) * 100, 1),
                    "free_gb": round(disk_free_gb, 2),
                    "status": "🟢 Normal" if disk_free_gb > 5 else "🟡 Low" if disk_free_gb > 1 else "🔴 Critical"
                },
                "network": {
                    "bytes_sent": net_io.bytes_sent,
                    "bytes_recv": net_io.bytes_recv,
                    "packets_sent": net_io.packets_sent,
                    "packets_recv": net_io.packets_recv
                }
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def check_processes(self) -> dict:
        """Check VFS-related processes"""
        try:
            processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if any(keyword in cmdline.lower() for keyword in ['vfs', 'uvicorn', 'api_server', 'fastapi']):
                        processes.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "cmdline": cmdline[:100] + "..." if len(cmdline) > 100 else cmdline,
                            "cpu_percent": proc.info['cpu_percent'],
                            "memory_percent": proc.info['memory_percent'],
                            "status": "🟢 Running"
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return {
                "vfs_processes": processes,
                "total_count": len(processes),
                "api_server_running": any("api_server" in p["cmdline"] for p in processes)
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def check_api_server(self) -> dict:
        """Check API server health and endpoints"""
        try:
            # Basic connectivity
            start_time = time.time()
            try:
                response = requests.get(f"{self.base_url}/health", timeout=10)
                response_time = time.time() - start_time
                api_accessible = True
                status_code = response.status_code
            except requests.exceptions.RequestException as e:
                api_accessible = False
                response_time = None
                status_code = None
            
            # Port check
            port_listening = False
            try:
                connections = psutil.net_connections()
                port_listening = any(
                    conn.laddr.port == self.api_port and conn.status == 'LISTEN' 
                    for conn in connections
                )
            except:
                pass
            
            # Endpoint tests
            endpoints_status = {}
            if api_accessible:
                test_endpoints = ["/health", "/api/v1/status", "/api/v1/offices"]
                for endpoint in test_endpoints:
                    try:
                        resp = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                        endpoints_status[endpoint] = {
                            "status_code": resp.status_code,
                            "success": resp.status_code < 400
                        }
                    except Exception as e:
                        endpoints_status[endpoint] = {"error": str(e), "success": False}
            
            return {
                "api_accessible": api_accessible,
                "status_code": status_code,
                "response_time": response_time,
                "port_listening": port_listening,
                "endpoints": endpoints_status,
                "overall_status": "🟢 Healthy" if api_accessible and port_listening else "🔴 Unhealthy"
            }
            
        except Exception as e:
            return {"error": str(e), "overall_status": "🔴 Error"}
    
    def check_log_files(self) -> dict:
        """Check log files and recent entries"""
        try:
            log_info = {}
            log_dirs = ["logs", "logs/production", "backend/logs"]
            
            for log_dir in log_dirs:
                log_path = Path(log_dir)
                if not log_path.exists():
                    continue
                
                for log_file in log_path.glob("*.log"):
                    try:
                        stat = log_file.stat()
                        size_mb = stat.st_size / (1024 * 1024)
                        modified = datetime.fromtimestamp(stat.st_mtime)
                        
                        # Read last few lines
                        try:
                            with open(log_file, 'r', encoding='utf-8') as f:
                                lines = f.readlines()
                                last_lines = lines[-5:] if len(lines) > 5 else lines
                        except:
                            last_lines = ["Could not read log content"]
                        
                        log_info[str(log_file)] = {
                            "size_mb": round(size_mb, 2),
                            "modified": modified.isoformat(),
                            "last_lines": last_lines,
                            "status": "🟢 Active" if size_mb < 100 else "🟡 Large" if size_mb < 500 else "🔴 Very Large"
                        }
                    except Exception as e:
                        log_info[str(log_file)] = {"error": str(e)}
            
            return log_info
            
        except Exception as e:
            return {"error": str(e)}
    
    def check_network_connectivity(self) -> dict:
        """Check network connectivity and external services"""
        try:
            connectivity_tests = {
                "google_dns": "8.8.8.8",
                "telegram_api": "api.telegram.org",
                "vfs_netherlands": "www.vfsvisaservices.com"
            }
            
            results = {}
            
            for name, target in connectivity_tests.items():
                try:
                    if target.replace('.', '').isdigit():  # IP address
                        response = subprocess.run(
                            ['ping', '-c', '1', '-W', '5', target],
                            capture_output=True, timeout=10
                        )
                    else:  # Domain name
                        response = subprocess.run(
                            ['ping', '-c', '1', '-W', '5', target],
                            capture_output=True, timeout=10
                        )
                    
                    results[name] = {
                        "target": target,
                        "success": response.returncode == 0,
                        "status": "🟢 Reachable" if response.returncode == 0 else "🔴 Unreachable"
                    }
                except Exception as e:
                    results[name] = {
                        "target": target,
                        "error": str(e),
                        "status": "🔴 Error"
                    }
            
            return results
            
        except Exception as e:
            return {"error": str(e)}
    
    def auto_repair_attempt(self) -> dict:
        """Attempt automatic repairs for common issues"""
        try:
            repairs = []
            
            # Check if API server is not running
            api_status = self.check_api_server()
            if not api_status.get("api_accessible", False):
                repairs.append("API server not accessible - attempting restart")
                try:
                    # Try to start API server
                    os.chdir(self.vfs_dir)
                    subprocess.Popen([
                        sys.executable, "-m", "uvicorn",
                        "api_server:app",
                        "--host", "0.0.0.0",
                        "--port", str(self.api_port),
                        "--reload"
                    ])
                    repairs.append("✅ API server restart attempted")
                except Exception as e:
                    repairs.append(f"❌ API server restart failed: {e}")
            
            # Check system resources
            resources = self.check_system_resources()
            if resources.get("memory", {}).get("used_percent", 0) > 90:
                repairs.append("High memory usage - forcing garbage collection")
                try:
                    import gc
                    gc.collect()
                    repairs.append("✅ Garbage collection completed")
                except Exception as e:
                    repairs.append(f"❌ Garbage collection failed: {e}")
            
            # Check log file sizes
            logs = self.check_log_files()
            large_logs = [log for log, info in logs.items() if info.get("size_mb", 0) > 100]
            if large_logs:
                repairs.append(f"Large log files detected: {len(large_logs)} files")
                # Could implement log rotation here
            
            return {
                "repairs_attempted": repairs,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def generate_comprehensive_report(self) -> dict:
        """Generate comprehensive health report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "system_info": {
                "hostname": os.uname().nodename if hasattr(os, 'uname') else 'unknown',
                "platform": sys.platform,
                "python_version": sys.version.split()[0]
            },
            "python_environment": self.check_python_environment(),
            "system_resources": self.check_system_resources(),
            "processes": self.check_processes(),
            "api_server": self.check_api_server(),
            "log_files": self.check_log_files(),
            "network_connectivity": self.check_network_connectivity()
        }
        
        # Overall health score
        scores = []
        
        # API server score
        if report["api_server"].get("api_accessible", False):
            scores.append(25)
        
        # Resource score
        resources = report["system_resources"]
        cpu_score = 25 if resources.get("cpu", {}).get("percent", 100) < 70 else 15 if resources.get("cpu", {}).get("percent", 100) < 90 else 5
        memory_score = 25 if resources.get("memory", {}).get("used_percent", 100) < 70 else 15 if resources.get("memory", {}).get("used_percent", 100) < 90 else 5
        scores.extend([cpu_score, memory_score])
        
        # Process score
        if report["processes"].get("api_server_running", False):
            scores.append(25)
        
        overall_score = sum(scores)
        report["overall_health"] = {
            "score": overall_score,
            "max_score": 100,
            "percentage": overall_score,
            "status": "🟢 Excellent" if overall_score >= 80 else "🟡 Good" if overall_score >= 60 else "🟠 Fair" if overall_score >= 40 else "🔴 Poor"
        }
        
        return report

def main():
    """Command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description="VFS System Health Checker")
    parser.add_argument("--quick", action="store_true", help="Quick health check")
    parser.add_argument("--full", action="store_true", help="Full comprehensive report")
    parser.add_argument("--repair", action="store_true", help="Attempt auto-repair")
    parser.add_argument("--json", action="store_true", help="Output in JSON format")
    parser.add_argument("--api-only", action="store_true", help="Check API server only")
    
    args = parser.parse_args()
    
    checker = HealthChecker()
    
    if args.api_only:
        result = checker.check_api_server()
    elif args.repair:
        result = checker.auto_repair_attempt()
    elif args.full or not any([args.quick, args.repair, args.api_only]):
        result = checker.generate_comprehensive_report()
    else:  # quick
        result = {
            "api_server": checker.check_api_server(),
            "system_resources": checker.check_system_resources(),
            "processes": checker.check_processes()
        }
    
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        # Pretty print for human readability
        print("🏥 VFS SYSTEM HEALTH CHECK")
        print("=" * 50)
        
        if "overall_health" in result:
            health = result["overall_health"]
            print(f"Overall Health: {health['status']} ({health['score']}/100)")
            print()
        
        if "api_server" in result:
            api = result["api_server"]
            print(f"API Server: {api.get('overall_status', 'Unknown')}")
            if api.get("response_time"):
                print(f"Response Time: {api['response_time']:.2f}s")
            print()
        
        if "system_resources" in result:
            res = result["system_resources"]
            print("System Resources:")
            if "cpu" in res:
                print(f"  CPU: {res['cpu']['percent']:.1f}% {res['cpu']['status']}")
            if "memory" in res:
                print(f"  Memory: {res['memory']['used_percent']:.1f}% {res['memory']['status']}")
            if "disk" in res:
                print(f"  Disk: {res['disk']['used_percent']:.1f}% {res['disk']['status']}")
            print()
        
        if "repairs_attempted" in result:
            print("Auto-Repair Results:")
            for repair in result["repairs_attempted"]:
                print(f"  - {repair}")

if __name__ == "__main__":
    main()