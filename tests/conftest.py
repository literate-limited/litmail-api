import pytest
import asyncio
from httpx import AsyncClient
from uuid import uuid4

# Database fixtures
@pytest.fixture
def test_email():
    """Generate unique test email"""
    return f"test{uuid4().hex[:8]}@example.com"

@pytest.fixture
def test_password():
    """Valid test password"""
    return "TestPass123!Secure"

@pytest.fixture
def test_domain():
    """Test domain"""
    return f"test{uuid4().hex[:6]}.example.com"

@pytest.fixture
async def client():
    """FastAPI test client"""
    from api.main import app
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c

@pytest.fixture
async def auth_token(client, test_email, test_password):
    """Get JWT token for authenticated requests"""
    response = await client.post(
        "/api/v1/auth/signup",
        json={"email": test_email, "password": test_password}
    )
    if response.status_code in [200, 201]:
        return response.json().get("token")
    return None

@pytest.fixture
async def authenticated_client(client, auth_token):
    """Client with auth header"""
    client.headers.update({"Authorization": f"Bearer {auth_token}"})
    return client

@pytest.fixture
def event_loop():
    """Event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
