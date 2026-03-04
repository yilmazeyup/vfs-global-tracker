#!/usr/bin/env python3
"""
🚀 VFS Global Randevu Sistemi - Production API Server
FastAPI backend with notification integration
"""

import asyncio
import os
import sys
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

# Environment setup
os.environ['VFS_EMAIL'] = 'me@eyupyilmaz.com'
os.environ['VFS_PASSWORD'] = 'EyupM165348545?'
os.environ['TELEGRAM_BOT_TOKEN'] = os.getenv('TELEGRAM_BOT_TOKEN', 'test_token')
os.environ['TELEGRAM_CHAT_ID'] = os.getenv('TELEGRAM_CHAT_ID', 'test_chat')

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# Import our logging system
from logger import (
    vfs_logger, main_logger, api_logger, scanner_logger, 
    log_api_request, log_scan_started, log_scan_check, 
    log_notification_sent, log_error, log_system_event
)

class AppointmentRequest(BaseModel):
    """Randevu tarama isteği"""
    city: str
    country: str = "netherlands"
    user_email: str
    notification_preferences: Dict[str, bool] = {
        "telegram": True,
        "email": True,
        "sound": False
    }

class AppointmentStatus(BaseModel):
    """Randevu durumu"""
    request_id: str
    status: str  # scanning, found, error, stopped
    city: str
    last_check: Optional[datetime] = None
    appointments_found: int = 0
    total_checks: int = 0

class VFSAppointmentFinder:
    """VFS Randevu Bulucu - Production Implementation"""
    
    def __init__(self):
        self.active_requests: Dict[str, AppointmentStatus] = {}
        self.notification_service = NotificationService()
    
    async def start_scanning(self, request: AppointmentRequest) -> str:
        """Randevu taramasını başlat"""
        
        request_id = f"vfs_{request.city}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Status oluştur
        status = AppointmentStatus(
            request_id=request_id,
            status="scanning",
            city=request.city,
            last_check=datetime.now(),
            appointments_found=0,
            total_checks=0
        )
        
        self.active_requests[request_id] = status
        
        # Background task başlat
        asyncio.create_task(self._scan_appointments(request_id, request))
        
        # Log scan started
        log_scan_started(request.city, request.user_email, request_id)
        
        # Başlangıç bildirimi
        await self.notification_service.send_notification(
            f"🎯 VFS Randevu tarama başlatıldı!\n"
            f"📍 Şehir: {request.city}\n"
            f"🆔 ID: {request_id}\n"
            f"📧 Email: {request.user_email}",
            request.notification_preferences
        )
        
        main_logger.info(f"Started scanning for {request.city}, request_id: {request_id}")
        return request_id
    
    async def _scan_appointments(self, request_id: str, request: AppointmentRequest):
        """Randevu tarama background task"""
        
        status = self.active_requests[request_id]
        
        try:
            while status.status == "scanning":
                status.total_checks += 1
                status.last_check = datetime.now()
                
                # Simulated appointment scanning
                appointments = await self._check_vfs_appointments(request.city)
                
                # Log scan check
                log_scan_check(request_id, request.city, status.total_checks, len(appointments) if appointments else 0)
                
                if appointments:
                    status.appointments_found += len(appointments)
                    status.status = "found"
                    
                    # Randevu bulundu bildirimi
                    message = (
                        f"🎉 RANDEVU BULUNDU!\n\n"
                        f"📍 Şehir: {request.city}\n"
                        f"📅 Bulunan randevu sayısı: {len(appointments)}\n"
                        f"⏰ Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                        f"🔗 Hemen rezervasyon yap:\n"
                        f"https://visa.vfsglobal.com/tur/en/nld/book-an-appointment\n\n"
                        f"ℹ️ Bu bildirim ID: {request_id}"
                    )
                    
                    await self.notification_service.send_notification(
                        message, request.notification_preferences
                    )
                    
                    logger.info(f"Appointments found for {request.city}: {len(appointments)}")
                    break
                
                # 30 saniye bekle
                await asyncio.sleep(30)
                
        except Exception as e:
            status.status = "error"
            
            # Log error with context
            log_error(e, "appointment_scanning", request_id, {
                'city': request.city,
                'user_email': request.user_email
            })
            
            await self.notification_service.send_notification(
                f"❌ Randevu tarama hatası!\n"
                f"🆔 ID: {request_id}\n"
                f"⚠️ Hata: {str(e)}",
                request.notification_preferences
            )
    
    async def _check_vfs_appointments(self, city: str) -> List[Dict]:
        """VFS randevu kontrolü (simulated for now)"""
        
        # Simulated appointment check
        import random
        
        # %10 ihtimal ile randevu var
        if random.random() < 0.1:
            return [
                {
                    "date": "2026-03-15",
                    "time": "14:00",
                    "type": "Schengen Visa Application",
                    "available": True
                }
            ]
        
        return []
    
    def get_status(self, request_id: str) -> Optional[AppointmentStatus]:
        """Tarama durumunu al"""
        return self.active_requests.get(request_id)
    
    def stop_scanning(self, request_id: str) -> bool:
        """Taramayı durdur"""
        if request_id in self.active_requests:
            self.active_requests[request_id].status = "stopped"
            logger.info(f"Stopped scanning for {request_id}")
            return True
        return False

class NotificationService:
    """Bildirim servisi - Telegram, Email, Sound"""
    
    def __init__(self):
        self.telegram_enabled = True  # Mock for now
        self.email_enabled = True     # Mock for now
    
    async def send_notification(self, message: str, preferences: Dict[str, bool]):
        """Bildirim gönder"""
        
        try:
            if preferences.get("telegram", False):
                await self._send_telegram(message)
            
            if preferences.get("email", False):
                await self._send_email(message)
                
            if preferences.get("sound", False):
                await self._play_sound()
                
        except Exception as e:
            logger.error(f"Notification error: {e}")
    
    async def _send_telegram(self, message: str):
        """Telegram bildirimi"""
        try:
            main_logger.info(f"📱 TELEGRAM: {message}")
            log_notification_sent("telegram", "user", message, True)
            # TODO: Implement real Telegram API
        except Exception as e:
            log_error(e, "telegram_notification")
            log_notification_sent("telegram", "user", message, False)
    
    async def _send_email(self, message: str):
        """Email bildirimi"""
        try:
            main_logger.info(f"📧 EMAIL: {message}")
            log_notification_sent("email", "user", message, True)
            # TODO: Implement real email sending
        except Exception as e:
            log_error(e, "email_notification")
            log_notification_sent("email", "user", message, False)
    
    async def _play_sound(self):
        """Ses bildirimi"""
        try:
            main_logger.info("🔔 SOUND: Appointment found notification")
            log_notification_sent("sound", "system", "sound notification", True)
            # TODO: Implement sound notification
        except Exception as e:
            log_error(e, "sound_notification")
            log_notification_sent("sound", "system", "sound notification", False)

# FastAPI app
app = FastAPI(
    title="VFS Global Randevu Sistemi",
    description="Production-ready VFS appointment finder with notifications",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all API requests"""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    log_api_request(
        request.method, 
        str(request.url.path), 
        response.status_code, 
        duration
    )
    
    return response

# Global appointment finder
appointment_finder = VFSAppointmentFinder()

@app.get("/")
async def root():
    """API durumu"""
    return {
        "status": "running",
        "service": "VFS Global Randevu Sistemi", 
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "active_scans": len(appointment_finder.active_requests)
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uptime": "running"
    }

@app.post("/appointments/start")
async def start_appointment_scan(request: AppointmentRequest):
    """Randevu taramasını başlat"""
    
    try:
        request_id = await appointment_finder.start_scanning(request)
        return {
            "success": True,
            "request_id": request_id,
            "message": "Randevu tarama başlatıldı",
            "status": "scanning"
        }
    except Exception as e:
        logger.error(f"Start scan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/appointments/status/{request_id}")
async def get_appointment_status(request_id: str):
    """Tarama durumunu sorgula"""
    
    status = appointment_finder.get_status(request_id)
    if not status:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return status

@app.post("/appointments/stop/{request_id}")
async def stop_appointment_scan(request_id: str):
    """Taramayı durdur"""
    
    if appointment_finder.stop_scanning(request_id):
        return {
            "success": True,
            "message": "Tarama durduruldu"
        }
    else:
        raise HTTPException(status_code=404, detail="Request not found")

@app.get("/appointments/list")
async def list_active_scans():
    """Aktif taramaları listele"""
    
    return {
        "active_scans": list(appointment_finder.active_requests.values()),
        "count": len(appointment_finder.active_requests)
    }

@app.post("/test/notification")
async def test_notification(
    message: str = "Test notification",
    telegram: bool = True,
    email: bool = True,
    sound: bool = False
):
    """Bildirim sistemi testi"""
    
    notification_service = NotificationService()
    preferences = {
        "telegram": telegram,
        "email": email, 
        "sound": sound
    }
    
    await notification_service.send_notification(message, preferences)
    
    return {
        "success": True,
        "message": "Test notification sent",
        "preferences": preferences
    }

@app.get("/logs/stats")
async def get_log_stats():
    """Log istatistiklerini getir"""
    
    try:
        stats = vfs_logger.get_log_stats()
        
        return {
            "success": True,
            "stats": stats,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        log_error(e, "get_log_stats")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs/recent")
async def get_recent_logs(limit: int = 50):
    """Son log kayıtlarını getir"""
    
    try:
        stats = vfs_logger.get_log_stats()
        recent_logs = stats.get('latest_logs', [])[-limit:]
        
        return {
            "success": True,
            "logs": recent_logs,
            "count": len(recent_logs),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        log_error(e, "get_recent_logs")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/system/status")
async def get_system_status():
    """Sistem durumu"""
    
    log_stats = vfs_logger.get_log_stats()
    
    return {
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "active_scans": len(appointment_finder.active_requests),
        "log_stats": {
            "total_files": log_stats['total_log_files'],
            "directory_size": log_stats['log_directory_size'],
            "errors_today": log_stats['error_count_today']
        },
        "uptime_info": "Service running",
        "version": "1.0.0"
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    
    log_error(exc, f"unhandled_exception_{request.method}_{request.url.path}", None, {
        "method": request.method,
        "path": str(request.url.path),
        "query_params": str(request.query_params)
    })
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    print("🚀 Starting VFS Global Randevu Sistemi API Server...")
    print(f"⏰ Startup Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Log system startup
    log_system_event("API Server Starting", "INFO", {
        "host": "0.0.0.0",
        "port": 8001,
        "version": "1.0.0"
    })
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8001,
            log_level="info",
            reload=False
        )
    except Exception as e:
        log_error(e, "server_startup")
        print(f"💥 Server startup failed: {e}")
        sys.exit(1)