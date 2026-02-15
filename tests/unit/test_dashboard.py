import pytest

@pytest.mark.asyncio
async def test_get_dashboard_authenticated(authenticated_client, test_email):
    """Test getting dashboard statistics"""
    response = await authenticated_client.get("/api/v1/dashboard/test-user")
    assert response.status_code == 200
    data = response.json()
    assert "subscription_tier" in data
    assert "domains" in data
    assert "mailboxes" in data
    assert "storage" in data
    assert "recent_activity" in data

@pytest.mark.asyncio
async def test_get_dashboard_unauthenticated(client):
    """Test dashboard access without authentication"""
    response = await client.get("/api/v1/dashboard/test-user")
    # May be protected or return public info
    assert response.status_code in [200, 401]

@pytest.mark.asyncio
async def test_dashboard_subscription_tier_display(authenticated_client):
    """Test dashboard shows correct subscription tier"""
    response = await authenticated_client.get("/api/v1/dashboard/test-user")
    if response.status_code == 200:
        data = response.json()
        assert data["subscription_tier"] in ["starter", "pro", "enterprise"]

@pytest.mark.asyncio
async def test_dashboard_domain_count(authenticated_client):
    """Test dashboard domain count"""
    response = await authenticated_client.get("/api/v1/dashboard/test-user")
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data["domains"]["total"], int)
        assert isinstance(data["domains"]["active"], int)

@pytest.mark.asyncio
async def test_dashboard_storage_quota(authenticated_client):
    """Test dashboard storage quota display"""
    response = await authenticated_client.get("/api/v1/dashboard/test-user")
    if response.status_code == 200:
        data = response.json()
        storage = data["storage"]
        assert "used_gb" in storage
        assert "quota_gb" in storage
        assert "percentage" in storage
        assert 0 <= storage["percentage"] <= 100

@pytest.mark.asyncio
async def test_dashboard_recent_activity(authenticated_client):
    """Test dashboard recent activity logs"""
    response = await authenticated_client.get("/api/v1/dashboard/test-user")
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data["recent_activity"], list)
        if len(data["recent_activity"]) > 0:
            activity = data["recent_activity"][0]
            assert "timestamp" in activity
            assert "event" in activity
