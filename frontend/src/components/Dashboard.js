import React, { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import apiService from '../services/api';
import './Dashboard.css';

const Dashboard = ({ monitoring, setMonitoring }) => {
  const [stats, setStats] = useState({
    totalScans: 0,
    lastScan: null,
    appointmentsFound: 0,
    activeOffices: []
  });
  
  const [selectedCountry, setSelectedCountry] = useState('netherlands');
  const [selectedOffices, setSelectedOffices] = useState(['ankara', 'istanbul']);
  const [scanInterval, setScanInterval] = useState(15);
  const [apiConnected, setApiConnected] = useState(false);
  const [systemStats, setSystemStats] = useState(null);
  const [activeScans, setActiveScans] = useState([]);
  const [userEmail, setUserEmail] = useState('test@example.com');

  const countries = {
    turkey: { name: '🇹🇷 Türkiye (VFS)', offices: ['istanbul', 'ankara', 'izmir'] }
  };

  // Load system stats on component mount
  useEffect(() => {
    checkApiConnection();
    loadSystemStats();
    const interval = setInterval(loadSystemStats, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  const checkApiConnection = async () => {
    try {
      const result = await apiService.testConnection();
      setApiConnected(result.success);
      if (result.success) {
        toast.success('🌐 API bağlantısı başarılı!');
      } else {
        toast.error('❌ API bağlantısı başarısız: ' + result.error);
      }
    } catch (error) {
      setApiConnected(false);
      toast.error('❌ API bağlantı testi başarısız');
    }
  };

  const loadSystemStats = async () => {
    try {
      const stats = await apiService.getStats();
      setSystemStats(stats);
      setStats(prev => ({
        ...prev,
        totalScans: stats.scans_last_hour || 0,
        appointmentsFound: stats.appointments_found_today || 0,
        lastScan: stats.timestamp ? new Date(stats.timestamp).toLocaleTimeString('tr-TR') : null
      }));
    } catch (error) {
      console.error('Failed to load system stats:', error);
    }
  };

  const startMonitoring = async () => {
    if (selectedOffices.length === 0) {
      toast.error('Lütfen en az bir ofis seçin!');
      return;
    }

    if (!apiConnected) {
      toast.error('❌ API bağlantısı yok! Lütfen önce bağlantıyı kontrol edin.');
      return;
    }

    try {
      // Start scans for each selected office
      const newScans = [];
      for (const office of selectedOffices) {
        const scanRequest = {
          city: office.toLowerCase(),
          user_email: userEmail,
          scan_interval_minutes: scanInterval,
          max_scans: 100,
          notes: `Frontend scan for ${office}`
        };

        const result = await apiService.startScan(scanRequest);
        if (result.success) {
          newScans.push({
            requestId: result.request_id,
            city: office,
            status: 'active',
            startTime: new Date().toISOString()
          });
          toast.success(`🚀 ${office} taraması başlatıldı!`);
        }
      }

      setActiveScans(newScans);
      setMonitoring(true);
      toast.success('✅ Tüm taramalar başlatıldı!');

    } catch (error) {
      toast.error('❌ Tarama başlatılamadı: ' + error.message);
      console.error('Start monitoring error:', error);
    }
  };

  const stopMonitoring = async () => {
    try {
      // Stop all active scans
      for (const scan of activeScans) {
        await apiService.stopScan(scan.requestId);
        toast.info(`⏹️ ${scan.city} taraması durduruldu`);
      }

      setActiveScans([]);
      setMonitoring(false);
      toast.success('✅ Tüm taramalar durduruldu');

    } catch (error) {
      toast.error('❌ Tarama durdurulamadı: ' + error.message);
      console.error('Stop monitoring error:', error);
    }
  };

  const handleOfficeToggle = (office) => {
    if (monitoring) {
      toast.warning('⚠️ Tarama aktifken ofis seçimi değiştirilemez');
      return;
    }
    
    setSelectedOffices(prev => 
      prev.includes(office) 
        ? prev.filter(o => o !== office)
        : [...prev, office]
    );
  };

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>VFS Global Randevu Takip Sistemi</h1>
        <p className="subtitle">⚡ Manaliza Enterprise Solutions</p>
      </div>

      {/* Stats Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">🔍</div>
          <div className="stat-content">
            <h3>{stats.totalScans}</h3>
            <p>Toplam Tarama</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">⏰</div>
          <div className="stat-content">
            <h3>{stats.lastScan || '--:--'}</h3>
            <p>Son Tarama</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">📅</div>
          <div className="stat-content">
            <h3>{stats.appointmentsFound}</h3>
            <p>Bulunan Randevu</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">🏢</div>
          <div className="stat-content">
            <h3>{selectedOffices.length}</h3>
            <p>Aktif Ofis</p>
          </div>
        </div>
      </div>

      {/* Control Panel */}
      <div className="control-panel card">
        <h2>Tarama Ayarları</h2>
        
        <div className="control-group">
          <label>Ülke Seçimi</label>
          <select 
            value={selectedCountry} 
            onChange={(e) => setSelectedCountry(e.target.value)}
            className="select-input"
          >
            {Object.entries(countries).map(([code, country]) => (
              <option key={code} value={code}>{country.name}</option>
            ))}
          </select>
        </div>

        <div className="control-group">
          <label>Ofis Seçimi</label>
          <div className="office-checkboxes">
            {countries[selectedCountry].offices.map(office => (
              <label key={office} className="checkbox-label">
                <input
                  type="checkbox"
                  checked={selectedOffices.includes(office.toLowerCase())}
                  onChange={() => handleOfficeToggle(office.toLowerCase())}
                />
                <span>{office}</span>
              </label>
            ))}
          </div>
        </div>

        <div className="control-group">
          <label>Tarama Aralığı (saniye)</label>
          <input
            type="number"
            value={scanInterval}
            onChange={(e) => setScanInterval(e.target.value)}
            min="60"
            max="3600"
            className="input-field"
          />
        </div>

        <div className="control-actions">
          {!monitoring ? (
            <button onClick={startMonitoring} className="btn btn-primary">
              🚀 Taramayı Başlat
            </button>
          ) : (
            <button onClick={stopMonitoring} className="btn btn-danger">
              ⏹️ Taramayı Durdur
            </button>
          )}
        </div>
      </div>

      {/* Live Status */}
      {monitoring && (
        <div className="live-status card">
          <div className="live-header">
            <h2>🔴 Canlı Tarama</h2>
            <span className="pulse"></span>
          </div>
          <div className="scanning-animation">
            <div className="scanner"></div>
            <p>Randevular taranıyor...</p>
          </div>
          <div className="scanning-offices">
            {selectedOffices.map(office => (
              <div key={office} className="office-status">
                <span className="office-name">{office.charAt(0).toUpperCase() + office.slice(1)}</span>
                <span className="status-active">● Aktif</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      <div className="activity-log card">
        <h2>Son Aktiviteler</h2>
        <div className="activity-list">
          <div className="activity-item">
            <span className="activity-time">{new Date().toLocaleTimeString('tr-TR')}</span>
            <span className="activity-text">Sistem başlatıldı</span>
          </div>
          {monitoring && (
            <div className="activity-item">
              <span className="activity-time">{new Date().toLocaleTimeString('tr-TR')}</span>
              <span className="activity-text">Tarama başladı - {selectedCountry.toUpperCase()}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;