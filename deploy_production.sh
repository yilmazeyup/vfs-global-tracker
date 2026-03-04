#!/bin/bash

# VFS Tracker - Production Deployment Script
# Deploys API server on port 3002 with PM2 management

set -e

echo "🚀 VFS Tracker - Production Deployment"
echo "========================================"

# Variables
PROJECT_DIR="/home/eyupyilmaz/.openclaw/workspace/vfs_global_randevu_sistemi"
APP_NAME="vfs-tracker-api"
PORT=3002

cd $PROJECT_DIR

# 1. Stop existing server if running
echo "🛑 Stopping existing server..."
pkill -f "api_server_v2.py" || true
pm2 delete $APP_NAME || true

# 2. Activate virtual environment and install dependencies
echo "📦 Setting up environment..."
source vfs_env/bin/activate
pip install --upgrade pip
pip install -r requirements_minimal.txt

# 3. Database setup
echo "🗄️ Setting up database..."
python3 -c "
import psycopg2
try:
    conn = psycopg2.connect('postgresql://eyupyilmaz:HaberBulteni2026!@localhost:5432/vfs_tracker')
    print('✅ Database connection successful')
    conn.close()
except Exception as e:
    print(f'❌ Database error: {e}')
    exit(1)
"

# 4. Test API server
echo "🧪 Testing API server..."
python3 api_server_v2.py &
API_PID=$!
sleep 5

# Test health endpoint
if curl -f -s http://localhost:$PORT/health > /dev/null; then
    echo "✅ API server test successful"
    kill $API_PID
else
    echo "❌ API server test failed"
    kill $API_PID || true
    exit 1
fi

# Wait for process to stop
sleep 2

# 5. Create PM2 ecosystem file
echo "⚙️ Creating PM2 configuration..."
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [{
    name: '$APP_NAME',
    script: 'vfs_env/bin/python3',
    args: 'api_server_v2.py',
    cwd: '$PROJECT_DIR',
    instances: 1,
    exec_mode: 'fork',
    watch: false,
    max_memory_restart: '500M',
    env: {
      NODE_ENV: 'production',
      PORT: $PORT
    },
    log_file: './logs/pm2.log',
    out_file: './logs/pm2-out.log',
    error_file: './logs/pm2-error.log',
    log_date_format: 'YYYY-MM-DD HH:mm:ss',
    merge_logs: true,
    autorestart: true,
    max_restarts: 10,
    min_uptime: '10s'
  }]
}
EOF

# 6. Start with PM2
echo "🚀 Starting with PM2..."
pm2 start ecosystem.config.js

# 7. Setup auto-start
echo "🔄 Setting up auto-start..."
pm2 save
pm2 startup systemd -u eyupyilmaz --hp /home/eyupyilmaz

# 8. Verify deployment
echo "✅ Verifying deployment..."
sleep 3

if curl -f -s http://localhost:$PORT/health > /dev/null; then
    echo "✅ Production deployment successful!"
    
    # Show status
    echo ""
    echo "📊 Service Status:"
    pm2 list
    
    echo ""
    echo "🌐 API Endpoints:"
    echo "  - Health: http://20.17.177.172:$PORT/health"
    echo "  - Stats: http://20.17.177.172:$PORT/stats"  
    echo "  - Offices: http://20.17.177.172:$PORT/offices"
    echo "  - Docs: http://20.17.177.172:$PORT/docs"
    
    echo ""
    echo "🎯 Production URL: http://20.17.177.172:$PORT"
    echo "✅ Deployment completed successfully!"
    
else
    echo "❌ Production deployment failed!"
    pm2 logs $APP_NAME --lines 20
    exit 1
fi