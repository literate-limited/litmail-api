import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_signup_valid(client, test_email, test_password):
    """Test valid user signup"""
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    assert response.status_code in [200, 201]
    data = response.json()
    assert "token" in data or "user" in data
    assert test_email in str(data)

@pytest.mark.asyncio
async def test_signup_duplicate_email(client, test_email, test_password):
    """Test signup with duplicate email"""
    await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    assert response.status_code in [400, 409]

@pytest.mark.asyncio
async def test_signup_invalid_email(client, test_password):
    """Test signup with invalid email"""
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": "notanemail", "password": test_password}
    )
    assert response.status_code in [400, 422]

@pytest.mark.asyncio
async def test_signup_missing_password(client, test_email):
    """Test signup without password"""
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email}
    )
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_signup_weak_password(client, test_email):
    """Test signup with weak password"""
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": "weak"}
    )
    assert response.status_code in [400, 422]

@pytest.mark.asyncio
async def test_login_valid(client, test_email, test_password):
    """Test valid login"""
    await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": test_email, "password": test_password}
    )
    assert response.status_code in [200, 201]
    assert "token" in response.json()

@pytest.mark.asyncio
async def test_login_invalid_password(client, test_email, test_password):
    """Test login with wrong password"""
    await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": test_email, "password": "wrongpassword"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_login_nonexistent_email(client):
    """Test login with non-existent email"""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "nouser@example.com", "password": "password"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_login_missing_fields(client):
    """Test login with missing fields"""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com"}
    )
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "healthy"
