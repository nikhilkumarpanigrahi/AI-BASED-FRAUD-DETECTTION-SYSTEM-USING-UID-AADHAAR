# 🚀 Production Deployment Guide

## Production Setup with Gunicorn

### Quick Start

```bash
# 1. Install production dependencies
pip install gunicorn

# 2. Run production server
python start_production_server.py
```

### Environment Variables

You can customize the production server using environment variables:

```bash
# Bind to specific address
export BIND_ADDRESS=0.0.0.0:5000

# Number of worker processes (recommended: 2x CPU cores)
export WORKERS=4

# Request timeout in seconds
export TIMEOUT=120

# Log level (debug, info, warning, error, critical)
export LOG_LEVEL=info
```

### Manual Gunicorn Command

You can also run Gunicorn directly:

```bash
gunicorn wsgi:app \
  --bind 0.0.0.0:5000 \
  --workers 4 \
  --timeout 120 \
  --log-level info \
  --access-logfile - \
  --error-logfile -
```

### Windows Production Server

For Windows, use `waitress` instead of Gunicorn:

```bash
# Install Waitress
pip install waitress

# Run with Waitress
waitress-serve --host=127.0.0.1 --port=5000 wsgi:app
```

Or create a script:

```bash
# start_production_windows.py
from waitress import serve
from app import app

if __name__ == '__main__':
    print("🚀 Starting production server on Windows...")
    print("   Available at: http://127.0.0.1:5000")
    serve(app, host='127.0.0.1', port=5000, threads=4)
```

### Nginx Reverse Proxy (Optional)

Create `/etc/nginx/sites-available/aadhaar-verify`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/aadhaar-verify /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Systemd Service (Linux)

Create `/etc/systemd/system/aadhaar-verify.service`:

```ini
[Unit]
Description=Aadhaar Verification System
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/ai-based-fraud-detection-system
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn wsgi:app --bind 127.0.0.1:5000 --workers 4 --timeout 120
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable aadhaar-verify
sudo systemctl start aadhaar-verify
```

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.8-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 5000

# Run with Gunicorn
CMD ["gunicorn", "wsgi:app", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120"]
```

Build and run:
```bash
docker build -t aadhaar-verify .
docker run -p 5000:5000 aadhaar-verify
```

### Security Recommendations

1. **Use HTTPS** with Let's Encrypt:
```bash
sudo certbot --nginx -d your-domain.com
```

2. **Set proper permissions**:
```bash
chmod 600 your-config-files
```

3. **Use firewall**:
```bash
sudo ufw allow 5000/tcp
```

4. **Monitor logs**:
```bash
# View logs
tail -f /var/log/aadhaar-verify/access.log

# Check status
sudo systemctl status aadhaar-verify
```

### Performance Tuning

- **Workers**: Use 2-4 workers (2x CPU cores)
- **Timeout**: Increase if processing large images
- **Memory**: Ensure sufficient RAM (4GB+ recommended)
- **GPU**: Use GPU acceleration if available for faster OCR

### Monitoring

Check application health:
```bash
curl http://localhost:5000/
```

View process status:
```bash
ps aux | grep gunicorn
```

Monitor resource usage:
```bash
htop
# or
watch -n 1 'ps aux | grep gunicorn'
```

---

## 🎯 Quick Reference

| Environment | Command |
|------------|---------|
| Development | `python app.py` |
| Production (Linux/Mac) | `python start_production_server.py` |
| Production (Windows) | `python start_production_windows.py` |
| Production (Manual) | `gunicorn wsgi:app --bind 0.0.0.0:5000` |
| Docker | `docker-compose up` |

---

For more information, see the project README.

