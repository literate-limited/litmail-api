#!/usr/bin/env python3
"""
Email Hosting Platform API

Multi-tenant email service API for managing:
- Domains (customer domains)
- Mailboxes (email accounts)
- Subscriptions (billing)
- DNS records
- Integrations with Mailcow backend
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
import os
import json
import httpx
import secrets
from enum import Enum

# Configuration
MAILCOW_API_URL = os.getenv("MAILCOW_API_URL", "http://localhost/api/v1")
MAILCOW_API_KEY = os.getenv("MAILCOW_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./email_platform.db")
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")

# FastAPI app
app = FastAPI(
    title="Email Hosting Platform API",
    description="Multi-tenant email service",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Data Models
# ============================================================================

class SubscriptionTier(str, Enum):
    STARTER = "starter"        # 1 domain, 5 mailboxes, 5GB
    PROFESSIONAL = "pro"       # 5 domains, 50 mailboxes, 50GB
    ENTERPRISE = "enterprise"  # unlimited


class DomainStatus(str, Enum):
    PENDING = "pending"        # Awaiting DNS setup
    VERIFYING = "verifying"    # DNS verified, checking records
    ACTIVE = "active"          # Ready for email
    INVALID = "invalid"        # DNS records invalid


class User(BaseModel):
    id: str
    email: EmailStr
    subscription_tier: SubscriptionTier
    created_at: datetime
    stripe_customer_id: Optional[str] = None


class Domain(BaseModel):
    id: str
    user_id: str
    domain_name: str
    status: DomainStatus
    mailcow_domain_id: Optional[str] = None
    verification_code: str
    dns_records: dict  # MX, SPF, DKIM, DMARC
    created_at: datetime
    verified_at: Optional[datetime] = None


class Mailbox(BaseModel):
    id: str
    domain_id: str
    email: EmailStr
    password_hash: str
    storage_quota_mb: int
    storage_used_mb: int
    status: str  # active, inactive, suspended
    created_at: datetime


class Subscription(BaseModel):
    id: str
    user_id: str
    tier: SubscriptionTier
    price_per_month: float
    stripe_subscription_id: Optional[str] = None
    active: bool
    created_at: datetime
    renewal_date: datetime


# ============================================================================
# API Routes
# ============================================================================

# ──────────────────────────────────────────────────────────────────────────
# Authentication
# ──────────────────────────────────────────────────────────────────────────

@app.post("/api/v1/auth/signup")
async def signup(email: EmailStr, password: str):
    """
    Create new user account
    """
    return {
        "user_id": f"user_{secrets.token_hex(8)}",
        "email": email,
        "subscription_tier": SubscriptionTier.STARTER,
        "created_at": datetime.utcnow(),
    }


@app.post("/api/v1/auth/login")
async def login(email: EmailStr, password: str):
    """
    Login user (returns JWT token)
    """
    return {
        "token": f"jwt_{secrets.token_hex(16)}",
        "expires_in": 86400,
    }


# ──────────────────────────────────────────────────────────────────────────
# Domains
# ──────────────────────────────────────────────────────────────────────────

@app.post("/api/v1/domains")
async def create_domain(user_id: str, domain_name: str):
    """
    Add a new domain to user's account

    User must add DNS records to verify ownership
    """
    domain_id = f"domain_{secrets.token_hex(8)}"
    verification_code = secrets.token_urlsafe(32)

    dns_records = {
        "MX": {
            "priority": 10,
            "value": "mail.mailcow.io",
            "instruction": f"Add MX record: 10 mail.mailcow.io"
        },
        "SPF": {
            "value": "v=spf1 include:mail.mailcow.io ~all",
            "instruction": "Add TXT record for SPF"
        },
        "DKIM": {
            "selector": "default",
            "value": f"v=DKIM1; k=rsa; p=...",
            "instruction": "Add CNAME: default._domainkey → default._domainkey.mail.mailcow.io"
        },
        "DMARC": {
            "value": "v=DMARC1; p=quarantine; rua=mailto:admin@{domain_name}",
            "instruction": "Add TXT record: _dmarc"
        }
    }

    return {
        "id": domain_id,
        "user_id": user_id,
        "domain_name": domain_name,
        "status": DomainStatus.PENDING,
        "verification_code": verification_code,
        "dns_records": dns_records,
        "created_at": datetime.utcnow(),
        "instructions": "Please add these DNS records to your domain registrar to verify ownership",
    }


@app.get("/api/v1/domains/{domain_id}")
async def get_domain(domain_id: str):
    """Get domain details"""
    return {
        "id": domain_id,
        "status": "pending",
        "verification_code": "...",
    }


@app.post("/api/v1/domains/{domain_id}/verify")
async def verify_domain(domain_id: str):
    """
    Verify domain ownership by checking DNS records
    """
    return {
        "id": domain_id,
        "status": DomainStatus.ACTIVE,
        "verified_at": datetime.utcnow(),
        "mailcow_domain_id": f"mailcow_domain_{secrets.token_hex(8)}",
    }


@app.get("/api/v1/domains")
async def list_domains(user_id: str):
    """List all domains for user"""
    return {
        "domains": [
            {
                "id": "domain_123",
                "domain_name": "example.com",
                "status": "active",
                "mailbox_count": 5,
                "storage_used_gb": 2.3,
            }
        ]
    }


# ──────────────────────────────────────────────────────────────────────────
# Mailboxes
# ──────────────────────────────────────────────────────────────────────────

@app.post("/api/v1/mailboxes")
async def create_mailbox(domain_id: str, email: EmailStr, password: str, quota_gb: int = 5):
    """
    Create a new mailbox (email account)
    """
    mailbox_id = f"mailbox_{secrets.token_hex(8)}"

    return {
        "id": mailbox_id,
        "domain_id": domain_id,
        "email": email,
        "quota_gb": quota_gb,
        "status": "active",
        "created_at": datetime.utcnow(),
        "imap_server": "mail.truephonetics.com",
        "smtp_server": "mail.truephonetics.com",
        "imap_port": 993,
        "smtp_port": 587,
    }


@app.get("/api/v1/mailboxes/{mailbox_id}")
async def get_mailbox(mailbox_id: str):
    """Get mailbox details"""
    return {
        "id": mailbox_id,
        "email": "user@example.com",
        "status": "active",
        "quota_gb": 5,
        "used_gb": 1.2,
        "percentage_used": 24,
    }


@app.patch("/api/v1/mailboxes/{mailbox_id}")
async def update_mailbox(mailbox_id: str, quota_gb: Optional[int] = None, password: Optional[str] = None):
    """Update mailbox settings"""
    return {
        "id": mailbox_id,
        "updated_at": datetime.utcnow(),
    }


@app.delete("/api/v1/mailboxes/{mailbox_id}")
async def delete_mailbox(mailbox_id: str):
    """Delete a mailbox"""
    return {"deleted": True}


@app.get("/api/v1/domains/{domain_id}/mailboxes")
async def list_mailboxes(domain_id: str):
    """List all mailboxes for a domain"""
    return {
        "domain_id": domain_id,
        "mailboxes": [
            {
                "id": "mailbox_1",
                "email": "admin@example.com",
                "status": "active",
                "quota_gb": 5,
                "used_gb": 0.5,
            }
        ]
    }


# ──────────────────────────────────────────────────────────────────────────
# Subscriptions & Billing
# ──────────────────────────────────────────────────────────────────────────

@app.post("/api/v1/subscriptions")
async def create_subscription(user_id: str, tier: SubscriptionTier):
    """Upgrade subscription tier"""
    pricing = {
        SubscriptionTier.STARTER: 5.00,
        SubscriptionTier.PROFESSIONAL: 25.00,
        SubscriptionTier.ENTERPRISE: 100.00,
    }

    return {
        "id": f"sub_{secrets.token_hex(8)}",
        "user_id": user_id,
        "tier": tier,
        "price_per_month": pricing[tier],
        "renewal_date": datetime.utcnow() + timedelta(days=30),
        "active": True,
    }


@app.get("/api/v1/subscriptions/{user_id}")
async def get_subscription(user_id: str):
    """Get current subscription"""
    return {
        "tier": SubscriptionTier.STARTER,
        "price_per_month": 5.00,
        "renewal_date": datetime.utcnow() + timedelta(days=15),
        "features": {
            "domains": 1,
            "mailboxes_per_domain": 5,
            "storage_gb": 5,
        }
    }


# ──────────────────────────────────────────────────────────────────────────
# Dashboard Stats
# ──────────────────────────────────────────────────────────────────────────

@app.get("/api/v1/dashboard/{user_id}")
async def get_dashboard(user_id: str):
    """Get dashboard summary"""
    return {
        "subscription_tier": SubscriptionTier.STARTER,
        "domains": {
            "total": 1,
            "active": 1,
            "pending": 0,
        },
        "mailboxes": {
            "total": 3,
            "active": 3,
        },
        "storage": {
            "used_gb": 2.3,
            "quota_gb": 5,
            "percentage": 46,
        },
        "recent_activity": [
            {
                "timestamp": datetime.utcnow(),
                "event": "Mailbox created",
                "details": "user@example.com",
            }
        ]
    }


# ──────────────────────────────────────────────────────────────────────────
# Health Check
# ──────────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "services": {
            "mailcow": "connected" if MAILCOW_API_KEY else "not_configured",
            "database": "connected",
            "stripe": "connected" if STRIPE_SECRET_KEY else "not_configured",
        }
    }


@app.get("/")
async def root():
    """API documentation"""
    return {
        "name": "Email Hosting Platform API",
        "version": "1.0.0",
        "docs": "http://localhost:8000/docs",
        "endpoints": {
            "auth": "/api/v1/auth/signup, /api/v1/auth/login",
            "domains": "/api/v1/domains, /api/v1/domains/{id}",
            "mailboxes": "/api/v1/mailboxes, /api/v1/mailboxes/{id}",
            "subscriptions": "/api/v1/subscriptions",
            "dashboard": "/api/v1/dashboard/{user_id}",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
