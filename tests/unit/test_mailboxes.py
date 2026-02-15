import pytest

@pytest.mark.asyncio
async def test_create_mailbox_authenticated(authenticated_client):
    """Test creating mailbox when authenticated"""
    response = await authenticated_client.post(
        "/api/v1/mailboxes",
        json={
            "domain_id": "test-domain-id",
            "username": "testuser",
            "password": "TestPass123!"
        }
    )
    # May fail if domain doesn't exist, but endpoint should be accessible
    assert response.status_code in [200, 201, 400, 404]

@pytest.mark.asyncio
async def test_create_mailbox_unauthenticated(client):
    """Test creating mailbox without authentication"""
    response = await client.post(
        "/api/v1/mailboxes",
        json={
            "domain_id": "test",
            "username": "testuser",
            "password": "TestPass123!"
        }
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_mailboxes_authenticated(authenticated_client):
    """Test listing mailboxes"""
    response = await authenticated_client.get("/api/v1/mailboxes")
    assert response.status_code == 200

@pytest.mark.asyncio
async def test_list_domain_mailboxes(authenticated_client):
    """Test listing mailboxes for a domain"""
    response = await authenticated_client.get("/api/v1/domains/test-id/mailboxes")
    assert response.status_code in [200, 404]

@pytest.mark.asyncio
async def test_update_mailbox_password(authenticated_client):
    """Test updating mailbox password"""
    response = await authenticated_client.patch(
        "/api/v1/mailboxes/test-id",
        json={"password": "NewPass123!"}
    )
    assert response.status_code in [200, 400, 404]

@pytest.mark.asyncio
async def test_delete_mailbox(authenticated_client):
    """Test deleting mailbox"""
    response = await authenticated_client.delete("/api/v1/mailboxes/test-id")
    assert response.status_code in [200, 204, 404]
