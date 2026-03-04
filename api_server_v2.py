"""
VFS Global Tracker - API Server v2
Production-Ready FastAPI Server with PostgreSQL Integration
Port: 3002 | Database: Local PostgreSQL
"""
import os
import sys
import asyncio
import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

import uvicorn
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Import configurations
from config_production import (
    DATABASE_CONFIG, API_CONFIG, VFS_CONFIG, 
    OFFICE_CONFIGS, SECURITY_CONFIG, get_db_url
)

# ===== LOGGING SETUP =====
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)-15s | %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('./logs/api_server.log')
    ]
)
logger = logging.getLogger("vfs.api")

# ===== DATABASE CONNECTION POOL =====
class DatabasePool:
    def __init__(self):
        self.pool = None
        
    async def initialize(self):
        """Initialize database connection pool"""
        try:
            # Simple connection for now, can upgrade to async pool later
            self.connection_params = {
                'host': DATABASE_CONFIG['host'],
                'port': DATABASE_CONFIG['port'],
                'database': DATABASE_CONFIG['database'],
                'user': DATABASE_CONFIG['user'],
                'password': DATABASE_CONFIG['password']
            }
            
            # Test connection
            conn = psycopg2.connect(**self.connection_params)
            conn.close()
            logger.info("✅ Database connection pool initialized")
            
        except Exception as e:
            logger.error(f"❌ Database connection failed: {e}")
            raise
    
    def get_connection(self):
        """Get database connection"""
        return psycopg2.connect(**self.connection_params, cursor_factory=RealDictCursor)

db_pool = DatabasePool()

# ===== PYDANTIC MODELS =====
class ScanRequest(BaseModel):
    city: str = Field(..., min_length=2, max_length=100)
    country: str = Field(default="turkey", max_length=100)
    user_email: str = Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')
    phone_number: Optional[str] = Field(None, max_length=20)
    scan_interval_minutes: int = Field(default=15, ge=5, le=60)
    max_scans: int = Field(default=100, ge=1, le=1000)
    preferred_dates: Optional[List[str]] = None
    notes: Optional[str] = Field(None, max_length=500)

class ScanResponse(BaseModel):
    success: bool
    message: str
    request_id: str
    scan_count: int = 0
    appointments_found: int = 0
    data: Optional[Dict[str, Any]] = None

class AppointmentInfo(BaseModel):
    appointment_id: str
    office_name: str
    city: str
    date: str
    time: str
    available_slots: int = 1
    status: str = "available"

# ===== FASTAPI APP SETUP =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting VFS API Server v2")
    await db_pool.initialize()
    yield
    # Shutdown
    logger.info("🛑 Shutting down VFS API Server")

app = FastAPI(
    title="VFS Global Tracker API",
    description="Advanced appointment tracking system for VFS Global centers",
    version="2.0.0",
    lifespan=lifespan
)

# ===== MIDDLEWARE =====
app.add_middleware(
    CORSMiddleware,
    allow_origins=SECURITY_CONFIG['cors_origins'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== DATABASE HELPERS =====
async def execute_query(query: str, params: tuple = None, fetch: str = None):
    """Execute database query with connection management"""
    try:
        conn = db_pool.get_connection()
        with conn.cursor() as cur:
            cur.execute(query, params)
            
            if fetch == 'one':
                result = cur.fetchone()
            elif fetch == 'all':
                result = cur.fetchall()
            else:
                result = cur.rowcount
                
            conn.commit()
            return result
            
    except Exception as e:
        logger.error(f"Database query failed: {e}")
        if 'conn' in locals():
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    finally:
        if 'conn' in locals():
            conn.close()

async def log_system_event(level: str, message: str, **kwargs):
    """Log system event to database"""
    try:
        query = """
            INSERT INTO system_logs (level, message, request_id, user_email, city, module, extra_data)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            level,
            message,
            kwargs.get('request_id'),
            kwargs.get('user_email'),
            kwargs.get('city'),
            'api_server_v2',
            json.dumps(kwargs.get('extra_data', {}))
        )
        await execute_query(query, params)
        
    except Exception as e:
        logger.error(f"Failed to log system event: {e}")

# ===== VFS SCANNER SIMULATOR =====
async def scan_appointments_mock(city: str, request_id: str) -> Dict[str, Any]:
    """Mock VFS appointment scanner for testing"""
    
    # Record scan start
    await log_system_event("INFO", f"VFS scan started for {city}", 
                          request_id=request_id, city=city)
    
    # Simulate scan delay
    await asyncio.sleep(2)
    
    # Mock appointment data (in production, this would be real scraping)
    mock_appointments = []
    
    # 30% chance of finding appointments
    import random
    if random.random() < 0.3:
        num_appointments = random.randint(1, 3)
        base_date = datetime.now() + timedelta(days=random.randint(7, 30))
        
        for i in range(num_appointments):
            appointment_date = base_date + timedelta(days=i)
            mock_appointments.append({
                "appointment_id": f"{city}_{appointment_date.strftime('%Y%m%d')}_{i+1}",
                "office_name": f"VFS Global {city.title()}",
                "city": city,
                "date": appointment_date.strftime("%Y-%m-%d"),
                "time": f"{random.randint(9, 16):02d}:{random.choice(['00', '30'])}",
                "available_slots": random.randint(1, 5),
                "status": "available"
            })
    
    # Store appointments in database
    if mock_appointments:
        for apt in mock_appointments:
            query = """
                INSERT INTO appointments 
                (appointment_id, office_name, city, date, time, datetime, available_slots, status, request_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (appointment_id) 
                DO UPDATE SET last_seen_at = CURRENT_TIMESTAMP, available_slots = EXCLUDED.available_slots
            """
            params = (
                apt["appointment_id"], apt["office_name"], apt["city"],
                apt["date"], apt["time"], 
                f"{apt['date']} {apt['time']}:00",
                apt["available_slots"], apt["status"], request_id
            )
            await execute_query(query, params)
    
    # Record scan completion
    await log_system_event("INFO", f"VFS scan completed for {city}: {len(mock_appointments)} appointments found",
                          request_id=request_id, city=city, extra_data={"appointments_count": len(mock_appointments)})
    
    return {
        "appointments_found": len(mock_appointments),
        "appointments": mock_appointments,
        "scan_duration": 2.0,
        "timestamp": datetime.now().isoformat()
    }

# ===== API ENDPOINTS =====

@app.get("/", response_model=dict)
async def root():
    """API Health check and info"""
    return {
        "service": "VFS Global Tracker API v2",
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "database": "postgresql",
        "port": API_CONFIG["port"]
    }

@app.get("/health", response_model=dict)
async def health_check():
    """Detailed health check including database"""
    try:
        # Test database connection
        result = await execute_query("SELECT COUNT(*) as count FROM scan_requests", fetch='one')
        db_status = "connected"
        total_requests = result['count'] if result else 0
        
    except Exception as e:
        db_status = f"error: {str(e)}"
        total_requests = 0
    
    return {
        "service": "VFS Global Tracker API v2",
        "status": "healthy" if db_status == "connected" else "degraded",
        "timestamp": datetime.now().isoformat(),
        "database": {
            "status": db_status,
            "total_requests": total_requests
        },
        "configuration": {
            "supported_cities": list(OFFICE_CONFIGS.keys()),
            "max_scans_per_request": 1000,
            "cors_enabled": SECURITY_CONFIG['cors_enabled']
        }
    }

@app.post("/appointments/start", response_model=ScanResponse)
async def start_appointment_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    """Start appointment scanning for a city"""
    
    # Generate request ID
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    request_id = f"vfs_{request.city}_{timestamp}"
    
    # Validate city
    if request.city.lower() not in OFFICE_CONFIGS:
        raise HTTPException(
            status_code=400, 
            detail=f"City '{request.city}' not supported. Available: {list(OFFICE_CONFIGS.keys())}"
        )
    
    try:
        # Store scan request in database
        query = """
            INSERT INTO scan_requests 
            (request_id, city, country, user_email, phone_number, scan_interval_minutes, max_scans, status, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            request_id, request.city.lower(), request.country.lower(),
            request.user_email, request.phone_number, 
            request.scan_interval_minutes, request.max_scans,
            'active', request.notes
        )
        await execute_query(query, params)
        
        # Log request start
        await log_system_event("INFO", f"Scan request started for {request.city}",
                              request_id=request_id, user_email=request.user_email, city=request.city)
        
        # Start background scanning
        background_tasks.add_task(perform_background_scan, request.city, request_id)
        
        return ScanResponse(
            success=True,
            message=f"Appointment scanning started for {request.city}",
            request_id=request_id,
            data={
                "city": request.city,
                "scan_interval": request.scan_interval_minutes,
                "max_scans": request.max_scans,
                "office_config": OFFICE_CONFIGS[request.city.lower()]
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to start scan: {e}")
        await log_system_event("ERROR", f"Failed to start scan for {request.city}: {str(e)}",
                              request_id=request_id, user_email=request.user_email, city=request.city)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/appointments/{request_id}", response_model=dict)
async def get_scan_status(request_id: str):
    """Get scan status and results"""
    
    # Get scan request info
    scan_query = """
        SELECT sr.*, 
               (SELECT COUNT(*) FROM appointments a WHERE a.request_id = sr.request_id AND a.status = 'available') as available_appointments
        FROM scan_requests sr 
        WHERE sr.request_id = %s
    """
    scan_result = await execute_query(scan_query, (request_id,), fetch='one')
    
    if not scan_result:
        raise HTTPException(status_code=404, detail="Scan request not found")
    
    # Get appointments
    apt_query = """
        SELECT appointment_id, office_name, city, date, time, available_slots, status, first_seen_at
        FROM appointments 
        WHERE request_id = %s AND status = 'available'
        ORDER BY date, time
    """
    appointments = await execute_query(apt_query, (request_id,), fetch='all')
    
    # Get recent scan history
    history_query = """
        SELECT scan_timestamp, appointments_found, scan_duration_seconds, scan_status
        FROM scan_history 
        WHERE request_id = %s 
        ORDER BY scan_timestamp DESC 
        LIMIT 5
    """
    scan_history = await execute_query(history_query, (request_id,), fetch='all')
    
    return {
        "request_id": request_id,
        "scan_info": dict(scan_result),
        "appointments": [dict(apt) for apt in appointments] if appointments else [],
        "scan_history": [dict(scan) for scan in scan_history] if scan_history else [],
        "summary": {
            "total_scans": scan_result['current_scan_count'],
            "available_appointments": scan_result['available_appointments'],
            "last_scan": scan_result['last_scan_at'],
            "status": scan_result['status']
        }
    }

@app.get("/offices", response_model=dict)
async def get_office_configurations():
    """Get supported office configurations"""
    return {
        "supported_offices": OFFICE_CONFIGS,
        "total_offices": len(OFFICE_CONFIGS),
        "countries": list(set(config["country"] for config in OFFICE_CONFIGS.values()))
    }

@app.get("/stats", response_model=dict)
async def get_system_statistics():
    """Get system statistics and metrics"""
    
    # Active scans
    active_scans = await execute_query(
        "SELECT COUNT(*) as count FROM scan_requests WHERE status = 'active'", 
        fetch='one'
    )
    
    # Total appointments found today
    today_appointments = await execute_query(
        "SELECT COUNT(*) as count FROM appointments WHERE DATE(first_seen_at) = CURRENT_DATE", 
        fetch='one'
    )
    
    # Recent scan activity
    recent_scans = await execute_query(
        "SELECT COUNT(*) as count FROM scan_history WHERE scan_timestamp >= NOW() - INTERVAL '1 hour'", 
        fetch='one'
    )
    
    # City breakdown
    city_stats = await execute_query(
        """
        SELECT city, COUNT(*) as total_requests, 
               SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active_requests
        FROM scan_requests 
        GROUP BY city
        """, 
        fetch='all'
    )
    
    return {
        "timestamp": datetime.now().isoformat(),
        "active_scans": active_scans['count'] if active_scans else 0,
        "appointments_found_today": today_appointments['count'] if today_appointments else 0,
        "scans_last_hour": recent_scans['count'] if recent_scans else 0,
        "city_breakdown": [dict(stat) for stat in city_stats] if city_stats else [],
        "system_health": "operational"
    }

@app.delete("/appointments/{request_id}")
async def stop_scan(request_id: str):
    """Stop appointment scanning"""
    
    # Update scan request status
    query = "UPDATE scan_requests SET status = 'stopped', updated_at = CURRENT_TIMESTAMP WHERE request_id = %s"
    rows_affected = await execute_query(query, (request_id,))
    
    if rows_affected == 0:
        raise HTTPException(status_code=404, detail="Scan request not found")
    
    await log_system_event("INFO", f"Scan stopped for request {request_id}", request_id=request_id)
    
    return {
        "success": True,
        "message": f"Scan {request_id} stopped successfully",
        "request_id": request_id
    }

# ===== BACKGROUND TASKS =====
async def perform_background_scan(city: str, request_id: str):
    """Perform background appointment scanning"""
    try:
        # Simulate scan
        scan_result = await scan_appointments_mock(city, request_id)
        
        # Update scan request
        update_query = """
            UPDATE scan_requests 
            SET current_scan_count = current_scan_count + 1, 
                last_scan_at = CURRENT_TIMESTAMP
            WHERE request_id = %s
        """
        await execute_query(update_query, (request_id,))
        
        # Record scan history
        history_query = """
            INSERT INTO scan_history 
            (request_id, city, appointments_found, scan_duration_seconds, scan_status, raw_response)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        await execute_query(history_query, (
            request_id, city, scan_result['appointments_found'], 
            scan_result['scan_duration'], 'completed',
            json.dumps(scan_result)
        ))
        
        logger.info(f"✅ Background scan completed for {city}: {scan_result['appointments_found']} appointments")
        
    except Exception as e:
        logger.error(f"❌ Background scan failed for {city}: {e}")
        await log_system_event("ERROR", f"Background scan failed: {str(e)}", 
                              request_id=request_id, city=city)

# ===== ERROR HANDLERS =====
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )

# ===== MAIN ENTRY POINT =====
if __name__ == "__main__":
    print("🚀 Starting VFS Global Tracker API Server v2")
    print(f"📍 Port: {API_CONFIG['port']}")
    print(f"📊 Database: {DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}")
    print(f"🏢 Supported offices: {', '.join(OFFICE_CONFIGS.keys())}")
    print("=" * 60)
    
    # Ensure logs directory exists
    os.makedirs('./logs', exist_ok=True)
    
    # Start server
    uvicorn.run(
        "api_server_v2:app",
        host=API_CONFIG["host"],
        port=API_CONFIG["port"],
        reload=API_CONFIG["reload"],
        log_level=API_CONFIG["log_level"]
    )