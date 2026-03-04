-- VFS Tracker Database Schema
-- PostgreSQL Tables for Appointment Tracking

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ===== SCAN REQUESTS TABLE =====
CREATE TABLE IF NOT EXISTS scan_requests (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    request_id VARCHAR(255) UNIQUE NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) DEFAULT 'turkey',
    user_email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(20),
    scan_type VARCHAR(50) DEFAULT 'standard',
    status VARCHAR(50) DEFAULT 'active',
    priority INTEGER DEFAULT 1,
    max_scans INTEGER DEFAULT 100,
    current_scan_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    last_scan_at TIMESTAMP,
    
    -- Scan configuration
    scan_interval_minutes INTEGER DEFAULT 15,
    notification_enabled BOOLEAN DEFAULT true,
    webhook_url VARCHAR(500),
    
    -- User preferences
    preferred_dates JSONB,
    preferred_times JSONB,
    notes TEXT
);

-- ===== APPOINTMENTS TABLE =====
CREATE TABLE IF NOT EXISTS appointments (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    request_id VARCHAR(255) REFERENCES scan_requests(request_id),
    appointment_id VARCHAR(255) UNIQUE,
    office_name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    
    -- Appointment details
    date DATE NOT NULL,
    time TIME NOT NULL,
    datetime TIMESTAMP NOT NULL,
    available_slots INTEGER DEFAULT 1,
    appointment_type VARCHAR(100),
    service_category VARCHAR(100),
    
    -- Status tracking
    status VARCHAR(50) DEFAULT 'available',
    first_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    disappeared_at TIMESTAMP,
    
    -- Metadata
    source_url VARCHAR(500),
    raw_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===== SCAN HISTORY TABLE =====
CREATE TABLE IF NOT EXISTS scan_history (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    request_id VARCHAR(255) REFERENCES scan_requests(request_id),
    scan_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    city VARCHAR(100) NOT NULL,
    
    -- Scan results
    appointments_found INTEGER DEFAULT 0,
    scan_duration_seconds DECIMAL(10,3),
    scan_status VARCHAR(50) DEFAULT 'completed',
    error_message TEXT,
    
    -- Technical details
    user_agent VARCHAR(500),
    ip_address INET,
    session_id VARCHAR(255),
    
    -- Response data
    raw_response JSONB,
    appointments_data JSONB
);

-- ===== NOTIFICATIONS TABLE =====
CREATE TABLE IF NOT EXISTS notifications (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    request_id VARCHAR(255) REFERENCES scan_requests(request_id),
    appointment_id UUID REFERENCES appointments(id),
    
    -- Notification details
    notification_type VARCHAR(50) NOT NULL, -- 'email', 'telegram', 'webhook'
    recipient VARCHAR(255) NOT NULL,
    subject VARCHAR(255),
    message TEXT NOT NULL,
    
    -- Status tracking
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'sent', 'failed'
    sent_at TIMESTAMP,
    delivery_status VARCHAR(100),
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    priority INTEGER DEFAULT 1,
    external_id VARCHAR(255)
);

-- ===== SYSTEM LOGS TABLE =====
CREATE TABLE IF NOT EXISTS system_logs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    level VARCHAR(20) NOT NULL, -- 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
    logger_name VARCHAR(100),
    message TEXT NOT NULL,
    
    -- Context
    request_id VARCHAR(255),
    user_email VARCHAR(255),
    city VARCHAR(100),
    module VARCHAR(100),
    function_name VARCHAR(100),
    line_number INTEGER,
    
    -- Technical details
    exception_type VARCHAR(255),
    exception_message TEXT,
    stack_trace TEXT,
    
    -- Additional data
    extra_data JSONB
);

-- ===== PERFORMANCE METRICS TABLE =====
CREATE TABLE IF NOT EXISTS performance_metrics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,6) NOT NULL,
    metric_unit VARCHAR(50),
    
    -- Context
    request_id VARCHAR(255),
    city VARCHAR(100),
    operation_type VARCHAR(100),
    
    -- Additional metadata
    tags JSONB,
    metadata JSONB
);

-- ===== INDEXES FOR PERFORMANCE =====
CREATE INDEX IF NOT EXISTS idx_scan_requests_status ON scan_requests(status);
CREATE INDEX IF NOT EXISTS idx_scan_requests_city ON scan_requests(city);
CREATE INDEX IF NOT EXISTS idx_scan_requests_created_at ON scan_requests(created_at);

CREATE INDEX IF NOT EXISTS idx_appointments_city_date ON appointments(city, date);
CREATE INDEX IF NOT EXISTS idx_appointments_status ON appointments(status);
CREATE INDEX IF NOT EXISTS idx_appointments_datetime ON appointments(datetime);

CREATE INDEX IF NOT EXISTS idx_scan_history_request_id ON scan_history(request_id);
CREATE INDEX IF NOT EXISTS idx_scan_history_timestamp ON scan_history(scan_timestamp);

CREATE INDEX IF NOT EXISTS idx_notifications_status ON notifications(status);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(notification_type);

CREATE INDEX IF NOT EXISTS idx_system_logs_timestamp ON system_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(level);

-- ===== FUNCTIONS & TRIGGERS =====

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to scan_requests
CREATE TRIGGER update_scan_requests_updated_at 
    BEFORE UPDATE ON scan_requests 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ===== VIEWS FOR ANALYTICS =====

-- Active scanning summary
CREATE OR REPLACE VIEW v_active_scans AS
SELECT 
    sr.city,
    sr.country,
    COUNT(*) as active_requests,
    AVG(sr.current_scan_count) as avg_scans_performed,
    MIN(sr.created_at) as oldest_request,
    MAX(sr.last_scan_at) as last_activity
FROM scan_requests sr 
WHERE sr.status = 'active'
GROUP BY sr.city, sr.country;

-- Appointment availability summary
CREATE OR REPLACE VIEW v_appointment_summary AS
SELECT 
    a.city,
    a.date,
    COUNT(*) as total_appointments,
    SUM(a.available_slots) as total_slots,
    COUNT(DISTINCT a.office_name) as offices_with_slots,
    MIN(a.first_seen_at) as first_discovered,
    MAX(a.last_seen_at) as last_seen
FROM appointments a 
WHERE a.status = 'available'
GROUP BY a.city, a.date
ORDER BY a.city, a.date;

-- System health metrics
CREATE OR REPLACE VIEW v_system_health AS
SELECT 
    DATE(timestamp) as date,
    level,
    COUNT(*) as log_count,
    COUNT(DISTINCT request_id) as unique_requests
FROM system_logs 
WHERE timestamp >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY DATE(timestamp), level
ORDER BY date DESC, level;

-- Performance summary
CREATE OR REPLACE VIEW v_performance_summary AS
SELECT 
    DATE(timestamp) as date,
    metric_name,
    AVG(metric_value) as avg_value,
    MIN(metric_value) as min_value,
    MAX(metric_value) as max_value,
    COUNT(*) as sample_count
FROM performance_metrics
WHERE timestamp >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY DATE(timestamp), metric_name
ORDER BY date DESC, metric_name;

-- ===== INITIAL DATA =====

-- Insert sample office configurations
INSERT INTO scan_requests (request_id, city, country, user_email, status, scan_interval_minutes)
VALUES 
    ('sample_istanbul', 'istanbul', 'turkey', 'sample@test.com', 'inactive', 15),
    ('sample_ankara', 'ankara', 'turkey', 'sample@test.com', 'inactive', 15),
    ('sample_izmir', 'izmir', 'turkey', 'sample@test.com', 'inactive', 15)
ON CONFLICT (request_id) DO NOTHING;

COMMIT;