# Email Hosting Platform - Deployment Guide

Complete setup for deploying a multi-tenant email hosting service.

## Quick Start (Local Development)

```bash
# Clone/navigate to email-platform directory
cd email-platform

# Create environment file
cat > .env << EOF
DB_PASSWORD=your_secure_password
MAILCOW_API_KEY=your_mailcow_api_key
STRIPE_SECRET_KEY=sk_test_xxxxx
STRIPE_PUBLIC_KEY=pk_test_xxxxx
JWT_SECRET=$(openssl rand -hex 32)
EOF

# Start all services
docker-compose up -d

# Services will be available at:
# - Dashboard: http://localhost:3000
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Database: localhost:5432
```

---

## Production Deployment (AWS Lightsail)

### Phase 1: Mailcow Setup

```bash
# 1. Create Lightsail instance (manual)
#    - Platform: Ubuntu 22.04 LTS
#    - Plan: Medium ($20/month)
#    - Name: mailcow-server
#    - Add key pair

# 2. SSH into instance
ssh -i your-key.pem ubuntu@YOUR_INSTANCE_IP

# 3. Download and run setup script
curl -O https://raw.githubusercontent.com/your-org/email-platform/main/deployment/setup-mailcow-on-instance.sh
bash setup-mailcow-on-instance.sh mail.truephonetics.com admin@truephonetics.com

# 4. Configure DNS records
#    - Add MX record
#    - Add SPF record
#    - Add DKIM record
#    - Add DMARC record
```

### Phase 2: API & Dashboard

```bash
# 1. Create second Lightsail instance for API
#    - Same as above
#    - Name: email-platform-api

# 2. Deploy via Docker
ssh -i your-key.pem ubuntu@API_INSTANCE_IP

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repo
git clone https://github.com/your-org/email-platform
cd email-platform

# Create environment
cat > .env << EOF
DB_PASSWORD=$(openssl rand -hex 16)
MAILCOW_API_URL=http://mailcow-ip/api/v1
MAILCOW_API_KEY=your_key_here
STRIPE_SECRET_KEY=sk_live_xxxxx
JWT_SECRET=$(openssl rand -hex 32)
EOF

# Start services
docker-compose up -d

# Configure DNS for dashboard
# - Point dashboard.yourdomain.com to API_INSTANCE_IP

# 3. Set up SSL (Let's Encrypt)
docker exec email-platform-api certbot certonly -d dashboard.yourdomain.com
```

### Phase 3: Monitoring & Scaling

```bash
# Monitor services
docker-compose logs -f api
docker-compose logs -f dashboard

# Backup database
docker exec email-platform-db pg_dump -U email_admin email_platform > backup.sql

# Scale API (if needed)
docker-compose up -d --scale api=3
```

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         Users                                │
└────┬─────────────────────────────────┬───────────────────────┘
     │                                 │
     │ Web Browser                     │ Email Clients
     │ (Dashboard)                     │ (Outlook, Apple Mail)
     │                                 │
┌────▼──────────────────┐    ┌─────────▼──────────────┐
│  Dashboard Frontend    │    │  Mailcow IMAP/SMTP    │
│  (Next.js on 3000)    │    │  (Port 993, 587)      │
└────┬──────────────────┘    └──────────────────────┘
     │
     │ API calls
     │
┌────▼────────────────────────────────────────────┐
│  FastAPI Backend (Port 8000)                    │
│  - User management                              │
│  - Domain management                            │
│  - Mailbox CRUD                                 │
│  - Subscription/Billing                         │
│  - DNS automation                               │
└────┬────────────────────────────────────────────┘
     │
     ├──────────────────┬──────────────────┬─────────────────┐
     │                  │                  │                 │
┌────▼─────┐  ┌─────────▼──┐  ┌──────────▼─┐  ┌────────────▼──┐
│PostgreSQL│  │  Mailcow   │  │   Redis    │  │   Stripe     │
│Database  │  │   Backend  │  │   Cache    │  │   Billing    │
└──────────┘  └────────────┘  └────────────┘  └──────────────┘
```

---

## API Endpoints

### Authentication
```
POST   /api/v1/auth/signup          - Create account
POST   /api/v1/auth/login           - Login
```

### Domains
```
POST   /api/v1/domains              - Add domain
GET    /api/v1/domains              - List domains
GET    /api/v1/domains/{id}         - Get domain details
POST   /api/v1/domains/{id}/verify  - Verify domain
```

### Mailboxes
```
POST   /api/v1/mailboxes            - Create mailbox
GET    /api/v1/mailboxes/{id}       - Get mailbox
PATCH  /api/v1/mailboxes/{id}       - Update mailbox
DELETE /api/v1/mailboxes/{id}       - Delete mailbox
GET    /api/v1/domains/{did}/mailboxes - List mailboxes
```

### Subscriptions
```
POST   /api/v1/subscriptions        - Create subscription
GET    /api/v1/subscriptions/{uid}  - Get subscription
```

### Dashboard
```
GET    /api/v1/dashboard/{uid}      - Dashboard summary
```

---

## Subscription Tiers

| Feature | Starter | Pro | Enterprise |
|---------|---------|-----|------------|
| Price | $5/mo | $25/mo | $100/mo |
| Domains | 1 | 5 | Unlimited |
| Mailboxes/Domain | 5 | 50 | Unlimited |
| Storage | 5GB | 50GB | 500GB |
| Support | Email | Priority | 24/7 |

---

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/db

# Mailcow
MAILCOW_API_URL=http://mailcow:80/api/v1
MAILCOW_API_KEY=your_api_key

# Stripe
STRIPE_SECRET_KEY=sk_live_xxxxx
STRIPE_PUBLIC_KEY=pk_live_xxxxx

# JWT
JWT_SECRET=your_random_secret_key

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Troubleshooting

### Mailcow not starting
```bash
ssh ubuntu@mailcow-ip
docker-compose logs mailcow
docker-compose ps
```

### API connection issues
```bash
docker-compose logs api
curl http://localhost:8000/health
```

### DNS not propagating
```bash
nslookup mail.yourdomain.com
dig mail.yourdomain.com MX
```

### Email not being delivered
1. Check SPF/DKIM/DMARC records
2. Verify domain reputation
3. Check Mailcow logs: `docker-compose logs mailcow`

---

## Security Checklist

- [ ] Enable HTTPS on dashboard
- [ ] Set strong DB password
- [ ] Rotate API keys
- [ ] Enable 2FA for admin accounts
- [ ] Configure backup strategy
- [ ] Set up monitoring/alerts
- [ ] Review GDPR/CCPA compliance
- [ ] Test disaster recovery

---

## Costs

**Monthly Breakdown:**
- Lightsail (Mailcow): $20
- Lightsail (API): $20
- Domain: $12
- Stripe fees: 2.2% + $0.30 per transaction
- **Total baseline: $52/month**

**Revenue per 50 customers:**
- 50 × $5 (Starter tier) = $250/month
- After Stripe fees: ~$210/month
- Profit: ~$160/month

(Scale accordingly with higher tiers)

---

## Next Steps

1. Deploy Mailcow instance
2. Configure DNS records
3. Deploy API & Dashboard
4. Test end-to-end: signup → domain → mailbox → email
5. Set up Stripe for billing
6. Launch beta program
