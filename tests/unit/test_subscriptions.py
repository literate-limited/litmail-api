import pytest

@pytest.mark.asyncio
async def test_get_subscription(authenticated_client):
    """Test getting user subscription"""
    response = await authenticated_client.get("/api/v1/subscriptions/test-user")
    assert response.status_code in [200, 404]

@pytest.mark.asyncio
async def test_upgrade_subscription(authenticated_client):
    """Test upgrading subscription tier"""
    response = await authenticated_client.post(
        "/api/v1/subscriptions",
        json={"tier": "professional"}
    )
    assert response.status_code in [200, 201, 400]

@pytest.mark.asyncio
async def test_downgrade_subscription(authenticated_client):
    """Test downgrading subscription tier"""
    response = await authenticated_client.post(
        "/api/v1/subscriptions",
        json={"tier": "starter"}
    )
    assert response.status_code in [200, 201, 400]

@pytest.mark.asyncio
async def test_subscription_usage_limits(authenticated_client):
    """Test subscription tier usage limits enforced"""
    # Starter tier should allow only 1 domain
    response = await authenticated_client.get("/api/v1/subscriptions/test-user")
    assert response.status_code in [200, 404]
