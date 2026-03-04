/**
 * VFS Tracker API Service
 * Handles all API communications with the backend
 */

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:3002';

class VFSApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
  }

  /**
   * Make HTTP request to API
   */
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    const config = {
      headers: { ...this.defaultHeaders, ...options.headers },
      ...options
    };

    try {
      console.log(`🌐 API Request: ${options.method || 'GET'} ${url}`);
      
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.message || `HTTP ${response.status}`);
      }

      console.log(`✅ API Success: ${endpoint}`);
      return data;

    } catch (error) {
      console.error(`❌ API Error: ${endpoint}`, error);
      throw error;
    }
  }

  /**
   * GET request
   */
  async get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }

  /**
   * POST request
   */
  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  /**
   * DELETE request
   */
  async delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  }

  // ===== API ENDPOINTS =====

  /**
   * Get API health status
   */
  async getHealth() {
    return this.get('/health');
  }

  /**
   * Get system statistics
   */
  async getStats() {
    return this.get('/stats');
  }

  /**
   * Get supported offices
   */
  async getOffices() {
    return this.get('/offices');
  }

  /**
   * Start appointment scanning
   */
  async startScan(scanRequest) {
    return this.post('/appointments/start', scanRequest);
  }

  /**
   * Get scan status and results
   */
  async getScanStatus(requestId) {
    return this.get(`/appointments/${requestId}`);
  }

  /**
   * Stop appointment scanning
   */
  async stopScan(requestId) {
    return this.delete(`/appointments/${requestId}`);
  }

  /**
   * Test API connection
   */
  async testConnection() {
    try {
      const response = await this.get('/');
      return {
        success: true,
        service: response.service,
        version: response.version,
        timestamp: response.timestamp
      };
    } catch (error) {
      return {
        success: false,
        error: error.message
      };
    }
  }
}

// Create and export singleton instance
const apiService = new VFSApiService();
export default apiService;

// Export individual methods for convenience
export const {
  getHealth,
  getStats,
  getOffices,
  startScan,
  getScanStatus,
  stopScan,
  testConnection
} = apiService;