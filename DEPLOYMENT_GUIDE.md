# 📚 DEPLOYMENT GUIDE - Scalable Video Calling System

**Last Updated**: January 2, 2026  
**Version**: 1.0.0  
**Status**: Production Ready

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Docker Setup](#docker-setup)
4. [Production Deployment](#production-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [Configuration Management](#configuration-management)
7. [Monitoring & Observability](#monitoring--observability)
8. [Scaling Configuration](#scaling-configuration)
9. [Troubleshooting](#troubleshooting)
10. [Performance Tuning](#performance-tuning)

---

## Prerequisites

### System Requirements

**Minimum**:
- 2 CPU cores
- 2GB RAM
- 10GB storage
- Linux/macOS/Windows with Docker support

**Recommended** (Production):
- 4+ CPU cores
- 4GB+ RAM
- 50GB+ storage (SSD)
- Multiple availability zones
- CDN for static content

### Software Requirements

- Docker Engine 20.10+
- Docker Compose 1.29+
- Python 3.9+ (for local development)
- PostgreSQL 12+ (for persistence)
- Redis 6+ (for state management)

### Optional Tools

- Kubectl 1.20+ (for Kubernetes)
- Helm 3+ (for Helm charts)
- Prometheus 2.0+ (for monitoring)
- Grafana 7.0+ (for dashboards)

---

## Local Development Setup

### 1. Clone Repository

```bash
git clone https://github.com/your-org/scalable-video-calling.git
cd scalable-video-calling
```

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt

# For development
pip install -r requirements-dev.txt
```

### 3. Configure Environment

```bash
# Copy template to .env
cp .env.template .env

# Edit for local development
nano .env
```

### 4. Run Locally

```bash
# Development with auto-reload
python main.py

# Or with uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Or with gunicorn
gunicorn --bind 0.0.0.0:8000 --workers 4 main:app
```

### 5. Access Application

```
Web: http://localhost:8000
Metrics: http://localhost:8888/metrics
API Docs: http://localhost:8000/docs
```

---

## Docker Setup

### 1. Build Docker Image

```bash
# Build from Dockerfile
docker build -t scalable-video-calling:latest .

# With build arguments
docker build \
  --build-arg PYTHON_VERSION=3.9 \
  -t scalable-video-calling:1.0.0 .
```

### 2. Run Single Container

```bash
# Basic run
docker run -d \
  -p 8000:8000 \
  -p 8888:8888 \
  -e LOG_LEVEL=INFO \
  scalable-video-calling:latest

# With volume mounts
docker run -d \
  --name video-calling \
  -p 8000:8000 \
  -p 8888:8888 \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/data:/app/data \
  -e SERVER_HOST=0.0.0.0 \
  -e REDIS_URL=redis://redis:6379 \
  scalable-video-calling:latest
```

### 3. Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down

# Remove volumes (cleanup)
docker-compose down -v
```

### 4. Docker Compose with Monitoring

```bash
# Start with Prometheus and Grafana
docker-compose --profile monitoring up -d

# Access Prometheus: http://localhost:9090
# Access Grafana: http://localhost:3000 (admin/admin)
```

### 5. Health Check

```bash
# App health
curl http://localhost:8000/health

# Metrics
curl http://localhost:8888/metrics

# Redis
docker-compose exec redis redis-cli ping

# Database
docker-compose exec postgres psql -U postgres -d video_calling -c "SELECT 1"
```

---

## Production Deployment

### 1. Create .env for Production

```bash
# Copy template
cp .env.template .env.production

# Critical production settings
cat .env.production | grep -E "^SECRET_KEY=|^ENVIRONMENT="
```

**Key settings**:
```env
ENVIRONMENT=production
LOG_LEVEL=WARNING
SECRET_KEY=<generate-secure-key>
JWT_TOKEN_EXPIRY=3600
API_AUTH_ENABLED=true
RATE_LIMIT_REQUESTS_PER_MINUTE=60
REDIS_URL=redis://redis:6379
DATABASE_URL=postgresql://user:password@postgres:5432/video_calling
```

### 2. Deploy with Docker Compose

```bash
# Load environment
export $(cat .env.production | xargs)

# Start services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Verify
docker-compose ps
docker-compose logs app
```

### 3. Reverse Proxy Setup (Nginx)

```nginx
# /etc/nginx/sites-available/video-calling
upstream app {
    server localhost:8000;
    keepalive 32;
}

upstream metrics {
    server localhost:8888;
}

server {
    listen 80;
    server_name video.example.com;
    
    client_max_body_size 100M;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name video.example.com;
    
    ssl_certificate /etc/letsencrypt/live/video.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/video.example.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # Main application
    location / {
        proxy_pass http://app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
    
    # Metrics (internal only)
    location /metrics {
        proxy_pass http://metrics;
        allow 10.0.0.0/8;          # Internal only
        allow 192.168.0.0/16;
        deny all;
    }
}
```

### 4. Enable SSL Certificate (Let's Encrypt)

```bash
# Install certbot
apt-get install certbot python3-certbot-nginx

# Get certificate
certbot certonly --nginx -d video.example.com

# Auto-renewal
systemctl enable certbot.timer
```

### 5. Configure Systemd Service

```bash
# /etc/systemd/system/video-calling.service
[Unit]
Description=Scalable Video Calling System
After=docker.service
Requires=docker.service

[Service]
Type=forking
WorkingDirectory=/opt/video-calling
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
systemctl daemon-reload
systemctl enable video-calling
systemctl start video-calling
systemctl status video-calling
```

---

## Kubernetes Deployment

### 1. Create Kubernetes Namespace

```bash
kubectl create namespace video-calling
kubectl config set-context --current --namespace=video-calling
```

### 2. Create ConfigMap for Environment

```bash
kubectl create configmap app-config \
  --from-file=.env.production \
  -n video-calling
```

### 3. Create Secrets

```bash
# Create secret for sensitive data
kubectl create secret generic app-secrets \
  --from-literal=SECRET_KEY=$(openssl rand -base64 32) \
  --from-literal=DATABASE_PASSWORD=<password> \
  -n video-calling
```

### 4. Deploy Application

```yaml
# deployment.yml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: video-calling-app
  namespace: video-calling
spec:
  replicas: 3
  selector:
    matchLabels:
      app: video-calling
  template:
    metadata:
      labels:
        app: video-calling
    spec:
      containers:
      - name: app
        image: scalable-video-calling:latest
        ports:
        - containerPort: 8000
        - containerPort: 8888
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: SECRET_KEY
        envFrom:
        - configMapRef:
            name: app-config
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: logs
          mountPath: /app/logs
      volumes:
      - name: logs
        emptyDir: {}
```

Deploy:
```bash
kubectl apply -f deployment.yml
kubectl get pods -n video-calling
kubectl logs -f deployment/video-calling-app -n video-calling
```

### 5. Create Service

```yaml
# service.yml
apiVersion: v1
kind: Service
metadata:
  name: video-calling-service
  namespace: video-calling
spec:
  type: LoadBalancer
  selector:
    app: video-calling
  ports:
  - port: 80
    targetPort: 8000
    protocol: TCP
    name: http
  - port: 8888
    targetPort: 8888
    protocol: TCP
    name: metrics
```

### 6. Create HPA (Auto-scaling)

```yaml
# hpa.yml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: video-calling-hpa
  namespace: video-calling
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: video-calling-app
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

## Configuration Management

### Environment Variables Priority

1. **Command-line arguments** (highest)
2. **.env file**
3. **Environment variables**
4. **Default values** (lowest)

### Load Configuration

```python
from config import load_config

config = load_config()
print(config.server_host)      # 0.0.0.0
print(config.server_port)      # 8000
print(config.log_level)        # INFO
```

### Override Configuration

```bash
# At container start
docker run -e LOG_LEVEL=DEBUG scalable-video-calling:latest

# In docker-compose
docker-compose -f docker-compose.yml \
  -f docker-compose.override.yml up
```

---

## Monitoring & Observability

### 1. Prometheus Setup

```yaml
# config/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'video-calling'
    static_configs:
      - targets: ['localhost:8888']
    scrape_interval: 5s
```

### 2. Grafana Dashboards

**Default dashboards**:
- System metrics (CPU, memory, disk)
- Network metrics (bitrate, latency, loss)
- Call statistics (active calls, duration)
- Error rates and response times

Access: http://localhost:3000

### 3. ELK Stack Integration

```json
// Logstash pipeline
input {
  file {
    path => "/app/logs/system.log"
    codec => json
  }
}

filter {
  date {
    match => ["timestamp", "ISO8601"]
    target => "@timestamp"
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "video-calling-%{+YYYY.MM.dd}"
  }
}
```

### 4. Alerts

**Key metrics to alert on**:
- CPU > 80%
- Memory > 85%
- Active calls > 500
- Error rate > 1%
- Response time > 5s
- Loss rate > 5%

---

## Scaling Configuration

### Horizontal Scaling

```bash
# Scale up/down
docker-compose up -d --scale app=5

# Kubernetes
kubectl scale deployment video-calling-app --replicas=5
```

### Load Balancer Configuration

```env
LOAD_BALANCER_ENABLED=true
LOAD_BALANCER_ALGORITHM=health_based
HEALTH_CHECK_INTERVAL=10
```

### Database Connection Pooling

```env
REDIS_POOL_SIZE=20
DATABASE_POOL_SIZE=10
```

---

## Troubleshooting

### Common Issues

**1. Connection refused on port 8000**
```bash
# Check if port is in use
lsof -i :8000

# Check container logs
docker-compose logs app

# Verify firewall
ufw allow 8000/tcp
```

**2. Redis connection failure**
```bash
# Check Redis status
docker-compose exec redis redis-cli ping

# Verify network
docker network inspect video-calling-network
```

**3. Out of memory**
```bash
# Check memory usage
docker stats

# Increase limits in docker-compose.yml
# Or restart with more memory
docker-compose down
docker-compose up -d
```

**4. High latency or packet loss**
```bash
# Check network metrics
curl http://localhost:8888/metrics | grep loss_rate

# Monitor with ping
ping -c 10 localhost
```

### Logs

```bash
# View logs
docker-compose logs -f app

# Export logs
docker-compose logs app > logs.txt

# JSON logs (for parsing)
docker-compose logs --follow --no-color app | jq '.'
```

### Health Check

```bash
# Full system health
curl http://localhost:8000/health/detailed

# Minimal health
curl http://localhost:8000/health
```

---

## Performance Tuning

### Network Tuning

```bash
# Increase file descriptors
ulimit -n 65536

# TCP buffer optimization
sysctl -w net.core.rmem_max=134217728
sysctl -w net.core.wmem_max=134217728
sysctl -w net.ipv4.tcp_rmem="4096 87380 134217728"
sysctl -w net.ipv4.tcp_wmem="4096 65536 134217728"
```

### Python Optimization

```python
# Use production WSGI server
# Gunicorn with 4 workers + 1000 connections per worker
gunicorn --workers 4 \
         --worker-connections 1000 \
         --backlog 2048 \
         --timeout 120 \
         main:app
```

### Database Optimization

```bash
# Connection pooling
REDIS_POOL_SIZE=20

# Query optimization
CREATE INDEX idx_call_room_id ON calls(room_id);
CREATE INDEX idx_call_start_time ON calls(start_time);

# Vacuum
VACUUM ANALYZE;
```

### Caching Strategy

```python
# Enable caching
from functools import lru_cache

@lru_cache(maxsize=128)
def get_user_config(user_id):
    return config.get(user_id)
```

---

## Production Checklist

- [ ] Environment variables configured
- [ ] SSL certificate installed
- [ ] Reverse proxy configured (Nginx/HAProxy)
- [ ] Database backups enabled
- [ ] Monitoring & alerting setup
- [ ] Log aggregation (ELK/CloudWatch)
- [ ] Auto-scaling configured
- [ ] Load balancer health checks
- [ ] Firewall rules configured
- [ ] Rate limiting enabled
- [ ] API authentication enabled
- [ ] CORS properly configured
- [ ] Health check endpoint verified
- [ ] Performance tested (100+ concurrent calls)
- [ ] Disaster recovery plan documented

---

## Support & Maintenance

### Backup Strategy

```bash
# Daily database backup
0 2 * * * docker-compose exec -T postgres pg_dump -U postgres video_calling > /backups/db-$(date +\%Y\%m\%d).sql

# Weekly full backup
0 3 * * 0 tar -czf /backups/full-$(date +\%Y\%m\%d).tar.gz /opt/video-calling
```

### Update Procedure

```bash
# 1. Pull latest image
docker pull scalable-video-calling:latest

# 2. Stop current container
docker-compose down

# 3. Start new version
docker-compose up -d

# 4. Verify health
docker-compose logs -f app
curl http://localhost:8000/health
```

### Rollback

```bash
# Rollback to previous version
docker-compose down
docker run -d \
  --name video-calling-app-old \
  scalable-video-calling:0.9.0

# Verify functionality
curl http://localhost:8000/health
```

---

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Prometheus Guide](https://prometheus.io/docs/)
- [WebRTC Best Practices](https://webrtc.org/deploy/)

---

**Version**: 1.0.0  
**Last Updated**: January 2, 2026  
**Status**: Production Ready ✅
