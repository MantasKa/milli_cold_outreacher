# MilliOutreacher Deployment Guide

## Overview

This guide covers deploying MilliOutreacher in various environments, from local development to production.

## Prerequisites

### System Requirements
- Python 3.10+
- Redis 6.0+
- SQLite 3.0+
- 4GB RAM minimum
- 10GB disk space

### External Dependencies
- OpenAI API key
- Internet connectivity for web scraping
- Optional: Additional AI model API keys (Claude, etc.)

## Local Development

### 1. Environment Setup

```bash
# Clone repository
git clone <repository-url>
cd MilliOutreacher

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create `.env` file:
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
GPT5_MODEL_NAME=gpt-5

# Lead Discovery Settings
LEAD_DISCOVERY_ENABLED=True
MAX_LEADS_PER_SESSION=1000
LEAD_VALIDATION_THRESHOLD=0.7
DISCOVERY_TIMEOUT=300

# Web Search Settings
WEB_SEARCH_ENABLED=True
SOCIAL_MEDIA_ENABLED=True
MAX_CONCURRENT_SEARCHES=5

# Database
DATABASE_URL=sqlite:///data/leads.db

# Redis
REDIS_URL=redis://localhost:6379

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### 3. Database Setup

```bash
# Initialize database
python setup_database.py

# Run migrations
python -m alembic upgrade head
```

### 4. Start Services

```bash
# Start Redis (if not running)
redis-server

# Start the application
python src/main.py
```

### 5. Access Services

- API: http://localhost:8000
- Dashboard: http://localhost:8501
- API Docs: http://localhost:8000/docs

## Docker Deployment

### 1. Create Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs data

# Expose ports
EXPOSE 8000 8501

# Start command
CMD ["python", "src/main.py"]
```

### 2. Create docker-compose.yml

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
      - "8501:8501"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - REDIS_URL=redis://redis:6379
      - DATABASE_URL=sqlite:///data/leads.db
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - redis
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

volumes:
  redis_data:
```

### 3. Deploy with Docker

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Production Deployment

### 1. Server Setup

#### Ubuntu/Debian
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.10
sudo apt install python3.10 python3.10-venv python3.10-dev -y

# Install Redis
sudo apt install redis-server -y

# Install Nginx
sudo apt install nginx -y

# Install Certbot for SSL
sudo apt install certbot python3-certbot-nginx -y
```

#### CentOS/RHEL
```bash
# Update system
sudo yum update -y

# Install Python 3.10
sudo yum install python3.10 python3.10-venv python3.10-devel -y

# Install Redis
sudo yum install redis -y

# Install Nginx
sudo yum install nginx -y

# Install Certbot for SSL
sudo yum install certbot python3-certbot-nginx -y
```

### 2. Application Deployment

```bash
# Create application user
sudo useradd -m -s /bin/bash millioutreacher

# Switch to application user
sudo su - millioutreacher

# Clone repository
git clone <repository-url>
cd MilliOutreacher

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create configuration
cp .env.example .env
# Edit .env with production values

# Initialize database
python setup_database.py
```

### 3. Systemd Service

Create `/etc/systemd/system/millioutreacher.service`:

```ini
[Unit]
Description=MilliOutreacher API
After=network.target redis.service

[Service]
Type=simple
User=millioutreacher
WorkingDirectory=/home/millioutreacher/MilliOutreacher
Environment=PATH=/home/millioutreacher/MilliOutreacher/venv/bin
ExecStart=/home/millioutreacher/MilliOutreacher/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable millioutreacher
sudo systemctl start millioutreacher
sudo systemctl status millioutreacher
```

### 4. Nginx Configuration

Create `/etc/nginx/sites-available/millioutreacher`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # API proxy
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Dashboard proxy
    location / {
        proxy_pass http://localhost:8501/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/millioutreacher /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. SSL Certificate

```bash
# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

### 6. Firewall Configuration

```bash
# Allow HTTP and HTTPS
sudo ufw allow 80
sudo ufw allow 443

# Allow SSH (if needed)
sudo ufw allow 22

# Enable firewall
sudo ufw enable
```

## Kubernetes Deployment

### 1. Create Namespace

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: millioutreacher
```

### 2. Create ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: millioutreacher-config
  namespace: millioutreacher
data:
  DATABASE_URL: "sqlite:///data/leads.db"
  REDIS_URL: "redis://redis-service:6379"
  LEAD_DISCOVERY_ENABLED: "True"
  MAX_LEADS_PER_SESSION: "1000"
  LEAD_VALIDATION_THRESHOLD: "0.7"
  DISCOVERY_TIMEOUT: "300"
  WEB_SEARCH_ENABLED: "True"
  SOCIAL_MEDIA_ENABLED: "True"
  MAX_CONCURRENT_SEARCHES: "5"
  LOG_LEVEL: "INFO"
```

### 3. Create Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: millioutreacher-secrets
  namespace: millioutreacher
type: Opaque
data:
  OPENAI_API_KEY: <base64-encoded-api-key>
```

### 4. Create Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: millioutreacher-app
  namespace: millioutreacher
spec:
  replicas: 3
  selector:
    matchLabels:
      app: millioutreacher
  template:
    metadata:
      labels:
        app: millioutreacher
    spec:
      containers:
      - name: app
        image: millioutreacher:latest
        ports:
        - containerPort: 8000
        - containerPort: 8501
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: millioutreacher-secrets
              key: OPENAI_API_KEY
        envFrom:
        - configMapRef:
            name: millioutreacher-config
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
        - name: logs-volume
          mountPath: /app/logs
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: millioutreacher-data
      - name: logs-volume
        persistentVolumeClaim:
          claimName: millioutreacher-logs
```

### 5. Create Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: millioutreacher-service
  namespace: millioutreacher
spec:
  selector:
    app: millioutreacher
  ports:
  - name: api
    port: 8000
    targetPort: 8000
  - name: dashboard
    port: 8501
    targetPort: 8501
  type: ClusterIP
```

### 6. Create Ingress

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: millioutreacher-ingress
  namespace: millioutreacher
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: your-domain.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: millioutreacher-service
            port:
              number: 8000
      - path: /
        pathType: Prefix
        backend:
          service:
            name: millioutreacher-service
            port:
              number: 8501
```

## Monitoring and Logging

### 1. Application Logs

```bash
# View application logs
sudo journalctl -u millioutreacher -f

# View specific log files
tail -f logs/app.log
tail -f logs/errors.log
tail -f logs/performance.log
```

### 2. System Monitoring

```bash
# Monitor system resources
htop
df -h
free -h

# Monitor Redis
redis-cli info
redis-cli monitor
```

### 3. Application Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check dashboard
curl http://localhost:8501
```

## Backup and Recovery

### 1. Database Backup

```bash
# Backup SQLite database
cp data/leads.db backups/leads_$(date +%Y%m%d_%H%M%S).db

# Automated backup script
#!/bin/bash
BACKUP_DIR="/home/millioutreacher/backups"
DB_PATH="/home/millioutreacher/MilliOutreacher/data/leads.db"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp $DB_PATH $BACKUP_DIR/leads_$DATE.db
find $BACKUP_DIR -name "leads_*.db" -mtime +30 -delete
```

### 2. Configuration Backup

```bash
# Backup configuration files
tar -czf config_backup_$(date +%Y%m%d_%H%M%S).tar.gz .env logs/
```

## Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   ```bash
   # Check Redis status
   sudo systemctl status redis
   
   # Start Redis
   sudo systemctl start redis
   ```

2. **Database Locked**
   ```bash
   # Check for running processes
   lsof data/leads.db
   
   # Restart application
   sudo systemctl restart millioutreacher
   ```

3. **Out of Memory**
   ```bash
   # Check memory usage
   free -h
   
   # Increase swap if needed
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

4. **API Timeout**
   ```bash
   # Check application logs
   sudo journalctl -u millioutreacher -f
   
   # Increase timeout in configuration
   # DISCOVERY_TIMEOUT=600
   ```

### Performance Optimization

1. **Database Optimization**
   ```sql
   -- Create indexes for better performance
   CREATE INDEX idx_leads_company_name ON discovered_leads(company_name);
   CREATE INDEX idx_leads_validation_score ON discovered_leads(validation_score);
   CREATE INDEX idx_leads_created_at ON discovered_leads(created_at);
   ```

2. **Redis Optimization**
   ```bash
   # Configure Redis for better performance
   echo "maxmemory 1gb" >> /etc/redis/redis.conf
   echo "maxmemory-policy allkeys-lru" >> /etc/redis/redis.conf
   sudo systemctl restart redis
   ```

3. **Application Optimization**
   ```bash
   # Increase worker processes
   # WORKER_PROCESSES=4
   
   # Enable gzip compression
   # GZIP_ENABLED=True
   ```

## Security Considerations

1. **API Security**
   - Implement authentication and authorization
   - Use HTTPS in production
   - Implement rate limiting
   - Validate all input data

2. **Database Security**
   - Use strong passwords
   - Enable encryption at rest
   - Regular security updates
   - Backup encryption

3. **Server Security**
   - Keep system updated
   - Use firewall rules
   - Regular security audits
   - Monitor access logs

## Scaling

### Horizontal Scaling

1. **Load Balancer**
   ```nginx
   upstream millioutreacher_backend {
       server 127.0.0.1:8000;
       server 127.0.0.1:8001;
       server 127.0.0.1:8002;
   }
   ```

2. **Multiple Instances**
   ```bash
   # Start multiple instances
   python src/main.py --port 8000 &
   python src/main.py --port 8001 &
   python src/main.py --port 8002 &
   ```

### Vertical Scaling

1. **Increase Resources**
   - More CPU cores
   - More RAM
   - Faster storage (SSD)
   - Better network

2. **Optimize Configuration**
   - Increase worker processes
   - Optimize database queries
   - Use connection pooling
   - Enable caching

## Maintenance

### Regular Tasks

1. **Daily**
   - Check application logs
   - Monitor system resources
   - Verify backups

2. **Weekly**
   - Update dependencies
   - Clean old logs
   - Check disk space

3. **Monthly**
   - Security updates
   - Performance review
   - Backup testing

### Updates

1. **Application Updates**
   ```bash
   # Pull latest changes
   git pull origin main
   
   # Install new dependencies
   pip install -r requirements.txt
   
   # Run migrations
   python -m alembic upgrade head
   
   # Restart application
   sudo systemctl restart millioutreacher
   ```

2. **System Updates**
   ```bash
   # Update system packages
   sudo apt update && sudo apt upgrade -y
   
   # Restart services
   sudo systemctl restart millioutreacher
   sudo systemctl restart redis
   sudo systemctl restart nginx
   ```
