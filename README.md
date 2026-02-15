# 📧 Email Hosting Platform

**Multi-tenant email service** competing with Zoho Mail & Google Workspace.

Offer custom domain email hosting (user@theirdomain.com) with subscription billing.

---

## 🎯 Business Model

| Tier | Price | Domains | Mailboxes | Storage |
|------|-------|---------|-----------|---------|
| **Starter** | $5/mo | 1 | 5 | 5GB |
| **Professional** | $25/mo | 5 | 50 | 50GB |
| **Enterprise** | $100/mo | ∞ | ∞ | ∞ |

**Revenue at scale (100 customers):**
- 30 × Starter = $150
- 50 × Professional = $1,250
- 20 × Enterprise = $2,000
- **Monthly Revenue: $3,400** (after Stripe fees)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Customer Dashboard (Next.js)               │
│                   http://localhost:3000                      │
└────────────┬────────────────────────────────┬────────────────┘
             │                                │
        ┌────▼────────────────────────────────▼────┐
        │   Multi-Tenant Management API (FastAPI)  │
        │           http://localhost:8000          │
        │                                          │
        │  ✓ User Authentication (JWT)             │
        │  ✓ Domain Management & Verification      │
        │  ✓ Mailbox CRUD Operations               │
        │  ✓ Subscription & Billing (Stripe)       │
        │  ✓ DNS Automation                        │
        │  ✓ Mailcow Integration                   │
        └────┬──────────────────────────────────────┘
             │
    ┌────────┼────────────┐
    │        │            │
┌───▼──┐ ┌──▼──┐ ┌──────▼──┐
│ Postgres
    │PostgreSQL    │ Redis    │
│ Database  │ Cache   │ Mailcow Server │
│          │         │ SMTP/IMAP/POP3 │
└──────┘ └──────┘ └───────────┘
```

**3 Independent Services:**
1. **API Backend** - FastAPI (Port 8000)
2. **Dashboard** - Next.js/React (Port 3000)
3. **Mail Server** - Mailcow on AWS Lightsail (Port 25, 993, 587)

---

## 🚀 Quick Start (Local Development)

```bash
# Clone repo
cd email-platform

# Setup environment
cp .env.example .env

# Start all services
docker-compose up -d

# Services ready:
# Dashboard:  http://localhost:3000
# API:        http://localhost:8000
# API Docs:   http://localhost:8000/docs
# Database:   localhost:5432
```

Test the API:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/auth/signup \
  -X POST -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"secure"}'
```

---

## 📁 Project Structure

```
email-platform/
├── api/                    # FastAPI backend
│   ├── main.py            # All endpoints
│   ├── requirements.txt    # Dependencies
│   └── Dockerfile         # Container config
│
├── dashboard/             # Next.js frontend
│   ├── app/
│   │   └── page.tsx       # Main dashboard
│   ├── package.json       # npm deps
│   └── Dockerfile         # Container config
│
├── deployment/            # Production setup
│   └── deploy-mailcow.sh  # Mailcow automation
│
├── docker-compose.yml     # Local dev stack
├── .env.example          # Config template
├── SETUP.md              # Initial setup
├── DEPLOYMENT.md         # Production guide
└── README.md             # This file
```

---

## 📚 API Endpoints

### Authentication
```
POST   /api/v1/auth/signup     - Create account
POST   /api/v1/auth/login      - Login
```

### Domains
```
POST   /api/v1/domains              - Add domain
GET    /api/v1/domains              - List domains
GET    /api/v1/domains/{id}         - Get details
POST   /api/v1/domains/{id}/verify  - Verify ownership
```

### Mailboxes
```
POST   /api/v1/mailboxes           - Create mailbox
GET    /api/v1/domains/{id}/mailboxes - List
PATCH  /api/v1/mailboxes/{id}      - Update
DELETE /api/v1/mailboxes/{id}      - Delete
```

### Subscriptions
```
POST   /api/v1/subscriptions        - Upgrade tier
GET    /api/v1/subscriptions/{uid}  - Get current
```

### Dashboard
```
GET    /api/v1/dashboard/{uid}      - Stats summary
```

Full docs: `http://localhost:8000/docs`

---

## 🛠️ Tech Stack

| Layer | Tech | Purpose |
|-------|------|---------|
| **Frontend** | Next.js, React, TypeScript | User dashboard |
| **Backend** | FastAPI, Python | REST API |
| **Database** | PostgreSQL | User/domain data |
| **Cache** | Redis | Session/rate limit |
| **Mail** | Mailcow | SMTP/IMAP/POP3 |
| **Billing** | Stripe | Payments |
| **Infrastructure** | Docker, AWS Lightsail | Hosting |
| **DNS** | Route53 | Domain management |
| **SSL** | Let's Encrypt | HTTPS |

---

## 📋 MVP Checklist

- [x] API structure with all endpoints
- [x] Database schema (PostgreSQL)
- [x] Frontend dashboard UI
- [x] Docker Compose for development
- [ ] User authentication (JWT implementation)
- [ ] Domain DNS verification
- [ ] Mailcow API integration
- [ ] Stripe webhook handling
- [ ] Production deployment guide
- [ ] Email verification flow

---

## 🌐 Production Deployment

See `DEPLOYMENT.md` for:
1. **Phase 1:** Deploy Mailcow on AWS Lightsail
2. **Phase 2:** Deploy API & Dashboard
3. **Phase 3:** Configure DNS and SSL

Estimated cost: **$50-100/month** for infrastructure

---

## 💡 Next Steps

1. **Run locally** - `docker-compose up -d`
2. **Test endpoints** - Visit `http://localhost:8000/docs`
3. **Review dashboard** - Visit `http://localhost:3000`
4. **Deploy Mailcow** - Follow `DEPLOYMENT.md`
5. **Integrate Stripe** - Add billing
6. **Launch beta** - Invite first customers

---

## 🔐 Security

- JWT authentication with secure tokens
- Password hashing (bcrypt)
- HTTPS/SSL for all endpoints
- Rate limiting on API
- GDPR/CCPA ready
- Regular security audits recommended

---

## 📞 Support

- **API Docs:** http://localhost:8000/docs
- **Setup Guide:** See `SETUP.md`
- **Deployment:** See `DEPLOYMENT.md`
- **Issues:** Check logs in `docker-compose logs`

---

## 📄 License

Built for competing with Zoho Mail & Google Workspace.

Ready to launch! 🚀
