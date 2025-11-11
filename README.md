# PDF Tools Platform - High-Revenue SaaS

A comprehensive PDF processing platform built for scale and revenue generation. Target: **$50,000+ monthly revenue** within 6 months through strategic AdSense monetization and subscription model.

## 🚀 Features

### Core PDF Tools (Phase 1)
- **PDF to Word** - 95%+ conversion accuracy
- **Merge PDF** - Combine multiple PDFs with drag-and-drop
- **Compress PDF** - Reduce file size by up to 90%
- **PDF to JPG** - High-quality image extraction
- **Split PDF** - Extract specific pages

### Revenue Model
- **Primary**: Google AdSense (60% of revenue)
- **Secondary**: PRO Subscriptions at $9.99/month (40% of revenue)

### Subscription Tiers

#### FREE Plan
- 2 conversions per day
- 10MB max file size
- Standard processing speed
- Ads displayed
- All PDF tools access

#### PRO Plan ($9.99/month)
- ✅ Unlimited conversions
- ✅ 100MB max file size
- ✅ 5x faster processing
- ✅ Zero advertisements
- ✅ Batch processing (20 files)
- ✅ Priority support
- ✅ API access (1000 calls/month)
- ✅ 7-day free trial

## 🏗️ Technology Stack

### Backend
- **Django 4.2+** with Django REST Framework
- **PostgreSQL 15** for database
- **Redis** for caching and message broker
- **Celery** for async task processing
- **Celery Beat** for scheduled tasks

### Frontend
- **React 18** with TypeScript
- **Redux Toolkit** for state management
- **Tailwind CSS** for styling
- **React Dropzone** for file uploads

### Infrastructure
- **Docker & Docker Compose** for containerization
- **Nginx** as reverse proxy and static file server
- **Gunicorn** for WSGI application server
- **Let's Encrypt** for SSL certificates

### Payment & Analytics
- **Stripe** for payment processing
- Custom analytics dashboard
- **Google AdSense** integration

## 📦 Installation & Setup

### Prerequisites
- Docker & Docker Compose
- Git
- Stripe account
- Google AdSense account

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd pdf_word
git checkout pdf_word_staging
```

2. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
```

3. **Build and start services**
```bash
docker-compose up -d --build
```

4. **Run migrations**
```bash
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

5. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Admin Panel: http://localhost:8000/admin

## 🔧 Configuration

### Environment Variables (.env)

```env
# Django
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com

# Database
DB_NAME=pdf_tools
DB_USER=postgres
DB_PASSWORD=your-secure-password
DB_HOST=db
DB_PORT=5432

# Stripe
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRO_PRICE_ID=price_...

# Google AdSense
ADSENSE_CLIENT_ID=ca-pub-...
```

### Stripe Setup

1. Create Stripe account at https://stripe.com
2. Create PRO plan product and get price ID
3. Set up webhook endpoint: `https://your-domain.com/api/v1/subscriptions/webhook/`
4. Add webhook secret to .env

### Google AdSense Setup

1. Apply for AdSense account
2. Get publisher ID (ca-pub-...)
3. Create ad units:
   - Header banner (728x90)
   - Content ads (336x280)
   - Sidebar (160x600)
   - Mobile ads (320x50)
   - Interstitial ads
4. Update AdSense client ID in `.env` and `frontend/public/index.html`

## 🚀 Deployment to Contabo VPS

### Server Requirements
- **Minimum**: VPS L (8 vCPU, 30GB RAM, 800GB SSD)
- **OS**: Ubuntu 22.04 LTS
- **Network**: 1Gbit connection

### Deployment Steps

1. **Connect to your VPS**
```bash
ssh root@your-server-ip
```

2. **Install Docker**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
apt install docker-compose-plugin
```

3. **Clone repository**
```bash
git clone <repository-url> /var/www/pdf-tools
cd /var/www/pdf-tools
git checkout pdf_word_staging
```

4. **Configure production settings**
```bash
cp .env.example .env
nano .env  # Edit with production values
```

5. **Set up SSL with Let's Encrypt**
```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d your-domain.com -d www.your-domain.com
```

6. **Start services**
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

7. **Set up backup cron**
```bash
crontab -e
# Add: 0 2 * * * /var/www/pdf-tools/scripts/backup.sh
```

## 📊 Monitoring & Analytics

### Built-in Analytics Dashboard
Access at `/api/v1/analytics/dashboard/` (admin only)

Tracks:
- Daily/Monthly active users
- Revenue metrics (AdSense + Subscriptions)
- Conversion success rates
- Tool usage statistics
- Server performance

### System Monitoring
```bash
# Check logs
docker-compose logs -f backend
docker-compose logs -f celery_worker

# Monitor resources
docker stats

# Check disk usage
df -h
```

## 🔐 Security Features

- JWT authentication with token refresh
- Rate limiting per IP
- File type validation
- Antivirus scanning (ClamAV)
- CORS protection
- SQL injection prevention
- XSS protection
- CSRF tokens
- Secure password hashing
- File auto-deletion after 1 hour

## 📈 Scaling Strategy

### Vertical Scaling
- Start: VPS L (8 vCPU, 30GB RAM)
- Month 3: VPS XL (12 vCPU, 48GB RAM)
- Month 6: Dedicated server or multiple VPS

### Horizontal Scaling (Future)
- Load balancer (Nginx)
- Multiple backend instances
- Separate file storage server
- Database read replicas
- CDN for static files (Cloudflare)

## 💰 Revenue Projections

### Conservative Estimates
- **Month 1**: $2,000 (AdSense only)
- **Month 3**: $10,000 (AdSense + 100 PRO subscribers)
- **Month 6**: $50,000+ (Scaled traffic + 1000 PRO subscribers)

### Cost Breakdown
**Monthly Operating Costs**: ~$356
- Contabo VPS L: $35
- Domain: $1
- Email service: $10
- Stripe fees: ~$300 (at scale)
- Backup storage: $10

**Break-even**: ~40 PRO subscribers

## 🛠️ Development

### Local Development Setup
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

# Frontend
cd frontend
npm install
npm start

# Celery worker (separate terminal)
celery -A config worker -l info

# Celery beat (separate terminal)
celery -A config beat -l info
```

### Running Tests
```bash
# Backend tests
docker-compose exec backend pytest

# Frontend tests
cd frontend && npm test
```

## 📝 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - Login and get JWT tokens
- `POST /api/v1/auth/token/refresh/` - Refresh access token
- `GET /api/v1/auth/profile/` - Get user profile

### Tool Endpoints
- `GET /api/v1/tools/list/` - Get all available tools
- `POST /api/v1/tools/convert/` - Upload and convert file
- `GET /api/v1/tools/status/{id}/` - Check conversion status
- `GET /api/v1/tools/download/{id}/` - Download converted file
- `GET /api/v1/tools/history/` - Get conversion history

### Subscription Endpoints
- `GET /api/v1/subscriptions/plans/` - Get subscription plans
- `POST /api/v1/subscriptions/trial/` - Start 7-day trial
- `POST /api/v1/subscriptions/checkout/` - Create Stripe checkout
- `POST /api/v1/subscriptions/cancel/` - Cancel subscription

## 🤝 Contributing

This is a proprietary project. For inquiries, contact the development team.

## 📄 License

Proprietary - All rights reserved

## 🔗 Links

- Production: https://your-domain.com
- Admin Panel: https://your-domain.com/admin
- API Docs: https://your-domain.com/api/docs

## 🆘 Support

For technical support or business inquiries:
- Email: support@your-domain.com
- Documentation: https://docs.your-domain.com

---

**Built to dominate the PDF tools market through superior UX and strategic monetization.**

Target: 1M+ users | $50,000+ monthly revenue | Market leader in 6 months
