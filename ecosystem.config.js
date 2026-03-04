module.exports = {
  apps: [{
    name: 'vfs-tracker-api',
    script: 'vfs_env/bin/python3',
    args: 'api_server_v2.py',
    cwd: '/home/eyupyilmaz/.openclaw/workspace/vfs_global_randevu_sistemi',
    instances: 1,
    exec_mode: 'fork',
    watch: false,
    max_memory_restart: '500M',
    env: {
      NODE_ENV: 'production',
      PORT: 3002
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
