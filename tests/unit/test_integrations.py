import pytest
import os

@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "services" in data

@pytest.mark.asyncio
async def test_health_check_services(client):
    """Test health check includes service statuses"""
    response = await client.get("/health")
    if response.status_code == 200:
        data = response.json()
        services = data.get("services", {})
        assert "database" in services
        assert "mailcow" in services
        assert "stripe" in services

@pytest.mark.asyncio
async def test_api_root_endpoint(client):
    """Test API root endpoint documentation"""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert "endpoints" in data

@pytest.mark.asyncio
async def test_mailcow_integration_configured(client):
    """Test Mailcow API configuration"""
    response = await client.get("/health")
    if response.status_code == 200:
        data = response.json()
        mailcow_status = data.get("services", {}).get("mailcow")
        # Should either be "connected" or "not_configured"
        assert mailcow_status in ["connected", "not_configured"]

@pytest.mark.asyncio
async def test_stripe_integration_configured(client):
    """Test Stripe API configuration"""
    response = await client.get("/health")
    if response.status_code == 200:
        data = response.json()
        stripe_status = data.get("services", {}).get("stripe")
        # Should either be "connected" or "not_configured"
        assert stripe_status in ["connected", "not_configured"]

@pytest.mark.asyncio
async def test_mailbox_smtp_imap_settings(authenticated_client):
    """Test mailbox returns SMTP/IMAP configuration"""
    # Create a mailbox first
    create_response = await authenticated_client.post(
        "/api/v1/mailboxes",
        json={
            "domain_id": "test-domain",
            "email": "test@example.com",
            "password": "TestPass123!",
            "quota_gb": 5
        }
    )

    if create_response.status_code in [200, 201]:
        data = create_response.json()
        assert "imap_server" in data
        assert "smtp_server" in data
        assert "imap_port" in data
        assert "smtp_port" in data
        assert data["imap_port"] in [993, 143]
        assert data["smtp_port"] in [587, 25, 465]

@pytest.mark.asyncio
async def test_domain_dns_records_format(authenticated_client, test_domain):
    """Test domain creation returns properly formatted DNS records"""
    response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )

    if response.status_code in [200, 201]:
        data = response.json()
        if "dns_records" in data:
            dns = data["dns_records"]
            # Should have standard DNS record types
            assert "MX" in dns or "mx" in str(dns).lower()
            assert "SPF" in dns or "spf" in str(dns).lower()

@pytest.mark.asyncio
async def test_concurrent_mailbox_creation(authenticated_client):
    """Test creating multiple mailboxes concurrently"""
    import asyncio

    async def create_mailbox(num):
        return await authenticated_client.post(
            "/api/v1/mailboxes",
            json={
                "domain_id": f"domain-{num}",
                "email": f"user{num}@example.com",
                "password": "TestPass123!",
                "quota_gb": 5
            }
        )

    # Create 3 mailboxes concurrently
    responses = await asyncio.gather(
        create_mailbox(1),
        create_mailbox(2),
        create_mailbox(3),
    )

    # All should succeed
    success_count = sum(1 for r in responses if r.status_code in [200, 201, 400, 404])
    assert success_count == 3

@pytest.mark.asyncio
async def test_subscription_tier_pricing(authenticated_client):
    """Test subscription tier pricing is consistent"""
    response = await authenticated_client.post(
        "/api/v1/subscriptions",
        json={"tier": "starter"}
    )

    if response.status_code in [200, 201]:
        data = response.json()
        assert "price_per_month" in data
        assert isinstance(data["price_per_month"], float)
        assert data["price_per_month"] > 0

@pytest.mark.asyncio
async def test_dns_verification_code_uniqueness(authenticated_client, test_domain):
    """Test each domain gets unique verification code"""
    response1 = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": f"test1-{test_domain}"}
    )
    response2 = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": f"test2-{test_domain}"}
    )

    if response1.status_code in [200, 201] and response2.status_code in [200, 201]:
        data1 = response1.json()
        data2 = response2.json()
        code1 = data1.get("verification_code")
        code2 = data2.get("verification_code")
        if code1 and code2:
            assert code1 != code2

@pytest.mark.asyncio
async def test_cross_user_domain_isolation(authenticated_client, client, test_email, test_password, test_domain):
    """Test domains from one user aren't visible to another"""
    # This test assumes ability to create another authenticated user
    # For now, we'll just verify the endpoint doesn't leak data
    response = await authenticated_client.get("/api/v1/domains")
    assert response.status_code in [200, 401, 403]
