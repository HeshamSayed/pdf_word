# PDF Tools Platform - Production Deployment Guide

Complete guide for deploying the PDF Tools platform to a Contabo VPS for production use.

## Prerequisites

- Contabo VPS L or higher (8 vCPU, 30GB RAM, 800GB SSD)
- Ubuntu 22.04 LTS
- Domain name pointed to your server IP
- Stripe account with PRO plan configured
- Google AdSense account approved

## Step-by-Step Deployment

### 1. Initial Server Setup

```bash
# Connect to your VPS
ssh root@your-server-ip

# Update system
apt update && apt upgrade -y

# Install required packages
apt install -y curl git ufw fail2ban

# Set up firewall
ufw allow 22/tcp  # SSH
ufw allow 80/tcp  # HTTP
ufw allow 443/tcp # HTTPS
ufw enable

# Configure fail2ban for security
systemctl enable fail2ban
systemctl start fail2ban
```

### 2. Install Docker

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
apt install docker-compose-plugin

# Verify installation
docker --version
docker compose version
```

### 3. Clone and Configure Application

```bash
# Create application directory
mkdir -p /var/www/pdf-tools
cd /var/www/pdf-tools

# Clone repository
git clone <your-repository-url> .
git checkout pdf_word_staging

# Set permissions
chown -R www-data:www-data /var/www/pdf-tools
chmod -R 755 /var/www/pdf-tools
```

### 4. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit with your production values
nano .env
```

**Critical environment variables:**

```env
# Django
SECRET_KEY=<generate-a-strong-random-key>
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database
DB_PASSWORD=<strong-database-password>

# Stripe (Use LIVE keys)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRO_PRICE_ID=price_...

# Google AdSense
ADSENSE_CLIENT_ID=ca-pub-your-id

# Email (for notifications)
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
```

### 5. Set Up SSL Certificates

```bash
# Install Certbot
apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
certbot certonly --standalone -d your-domain.com -d www.your-domain.com

# Certificates will be saved to:
# /etc/letsencrypt/live/your-domain.com/fullchain.pem
# /etc/letsencrypt/live/your-domain.com/privkey.pem

# Set up auto-renewal
systemctl enable certbot.timer
systemctl start certbot.timer
```

### 6. Update Nginx Configuration

```bash
# Edit nginx configuration
nano nginx/conf.d/default.conf
```

Update the server configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # ... rest of configuration
}
```

### 7. Build Frontend for Production

```bash
cd frontend

# Install dependencies
npm install

# Build production bundle
npm run build

# The build folder will be served by Nginx
```

### 8. Start Services

```bash
cd /var/www/pdf-tools

# Build and start all services
docker-compose up -d --build

# Verify all services are running
docker-compose ps

# Expected output:
# - pdf_tools_db (healthy)
# - pdf_tools_redis (healthy)
# - pdf_tools_backend (running)
# - pdf_tools_celery_worker (running)
# - pdf_tools_celery_beat (running)
# - pdf_tools_nginx (running)
```

### 9. Initialize Database

```bash
# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser for admin panel
docker-compose exec backend python manage.py createsuperuser

# Collect static files
docker-compose exec backend python manage.py collectstatic --noinput
```

### 10. Configure Stripe Webhooks

1. Go to Stripe Dashboard → Developers → Webhooks
2. Add endpoint: `https://your-domain.com/api/v1/subscriptions/webhook/`
3. Select events to listen for:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
4. Copy webhook signing secret to `.env`

### 11. Set Up Monitoring

```bash
# Create log directory
mkdir -p /var/log/pdf-tools

# Set up log rotation
cat > /etc/logrotate.d/pdf-tools << EOF
/var/log/pdf-tools/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0644 www-data www-data
    sharedscripts
}
EOF
```

### 12. Configure Automated Backups

```bash
# Create backup script
cat > /root/backup-pdf-tools.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/pdf-tools"
mkdir -p $BACKUP_DIR

# Backup database
docker-compose exec -T db pg_dump -U postgres pdf_tools > $BACKUP_DIR/db_$DATE.sql

# Backup media files
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /var/www/pdf-tools/backend/media

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
EOF

chmod +x /root/backup-pdf-tools.sh

# Add to crontab (runs daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /root/backup-pdf-tools.sh") | crontab -
```

### 13. Performance Optimization

```bash
# Optimize PostgreSQL
docker-compose exec db psql -U postgres -d pdf_tools -c "VACUUM ANALYZE;"

# Set up Redis persistence
docker-compose exec redis redis-cli CONFIG SET save "900 1 300 10 60 10000"

# Enable Nginx caching
mkdir -p /var/cache/nginx
chown -R www-data:www-data /var/cache/nginx
```

### 14. Health Checks

```bash
# Check all services
docker-compose ps

# Check backend health
curl https://your-domain.com/api/v1/tools/list/

# Check SSL
curl -I https://your-domain.com

# Monitor logs
docker-compose logs -f --tail=100
```

## Post-Deployment Checklist

- [ ] All Docker containers running
- [ ] SSL certificate valid
- [ ] Domain resolving correctly
- [ ] Backend API responding
- [ ] Frontend loading
- [ ] Admin panel accessible
- [ ] File uploads working
- [ ] PDF conversion working
- [ ] Stripe payments configured
- [ ] Webhooks receiving events
- [ ] Google AdSense ads showing
- [ ] Email notifications working
- [ ] Backup script running
- [ ] Monitoring set up
- [ ] Firewall configured
- [ ] SSL auto-renewal enabled

## Monitoring Commands

```bash
# View real-time logs
docker-compose logs -f backend
docker-compose logs -f celery_worker
docker-compose logs -f nginx

# Check resource usage
docker stats

# Check disk space
df -h

# Check system load
htop

# View conversion queue
docker-compose exec redis redis-cli LLEN celery

# Check database connections
docker-compose exec db psql -U postgres -d pdf_tools -c "SELECT count(*) FROM pg_stat_activity;"
```

## Troubleshooting

### Backend Not Responding
```bash
docker-compose restart backend
docker-compose logs backend
```

### Celery Workers Not Processing
```bash
docker-compose restart celery_worker
docker-compose exec redis redis-cli FLUSHALL  # Clear queue
```

### Database Connection Issues
```bash
docker-compose restart db
docker-compose exec backend python manage.py dbshell
```

### SSL Certificate Issues
```bash
certbot renew --dry-run
certbot certificates
```

### High Disk Usage
```bash
# Run cleanup task manually
docker-compose exec backend python manage.py shell
>>> from apps.tools.tasks import cleanup_old_files
>>> cleanup_old_files()
```

## Scaling Up

### When to Scale (Indicators)
- Server CPU > 80% sustained
- Memory usage > 85%
- Disk I/O bottleneck
- Queue length > 1000 jobs
- Response time > 2 seconds

### Vertical Scaling
```bash
# Upgrade to VPS XL
# 1. Take backup
/root/backup-pdf-tools.sh

# 2. Upgrade VPS via Contabo panel
# 3. Restart services
docker-compose down
docker-compose up -d
```

### Horizontal Scaling (Advanced)
1. Set up load balancer
2. Deploy multiple backend instances
3. Use shared Redis and PostgreSQL
4. Implement session storage in Redis
5. Use CDN for static files

## Security Hardening

```bash
# Disable root SSH login
nano /etc/ssh/sshd_config
# Set: PermitRootLogin no

# Set up SSH keys only
# Set: PasswordAuthentication no

# Restart SSH
systemctl restart sshd

# Install intrusion detection
apt install aide
aide --init
```

## Maintenance Schedule

**Daily**
- Automated backups (2 AM)
- Log rotation

**Weekly**
- Review error logs
- Check disk usage
- Review analytics

**Monthly**
- Security updates
- Database optimization
- SSL certificate check
- Performance review

## Support

For deployment issues, check:
- Logs: `docker-compose logs`
- System status: `docker-compose ps`
- Resource usage: `docker stats`

Contact: support@your-domain.com

---

**Production deployment complete! Your PDF Tools platform is now live and ready to generate revenue.**
