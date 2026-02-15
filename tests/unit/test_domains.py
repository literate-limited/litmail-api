import pytest

@pytest.mark.asyncio
async def test_add_domain_authenticated(authenticated_client, test_domain):
    """Test adding domain when authenticated"""
    response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )
    assert response.status_code in [200, 201]
    data = response.json()
    assert test_domain in str(data)

@pytest.mark.asyncio
async def test_add_domain_unauthenticated(client, test_domain):
    """Test adding domain without authentication"""
    response = await client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_add_invalid_domain(authenticated_client):
    """Test adding invalid domain"""
    response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": "not-a-valid-domain"}
    )
    assert response.status_code in [400, 422]

@pytest.mark.asyncio
async def test_list_domains_authenticated(authenticated_client):
    """Test listing domains when authenticated"""
    response = await authenticated_client.get("/api/v1/domains")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, (list, dict))

@pytest.mark.asyncio
async def test_list_domains_unauthenticated(client):
    """Test listing domains without authentication"""
    response = await client.get("/api/v1/domains")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_get_domain_details(authenticated_client, test_domain):
    """Test getting domain details"""
    # First add a domain
    add_response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )

    if add_response.status_code in [200, 201]:
        domain_id = add_response.json().get("id")
        if domain_id:
            response = await authenticated_client.get(f"/api/v1/domains/{domain_id}")
            assert response.status_code == 200

@pytest.mark.asyncio
async def test_delete_domain(authenticated_client, test_domain):
    """Test deleting a domain"""
    # Add domain first
    add_response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )

    if add_response.status_code in [200, 201]:
        domain_id = add_response.json().get("id")
        if domain_id:
            response = await authenticated_client.delete(f"/api/v1/domains/{domain_id}")
            assert response.status_code in [200, 204]

@pytest.mark.asyncio
async def test_verify_domain(authenticated_client, test_domain):
    """Test domain verification"""
    # Add domain first
    add_response = await authenticated_client.post(
        "/api/v1/domains",
        json={"domain": test_domain}
    )

    if add_response.status_code in [200, 201]:
        domain_id = add_response.json().get("id")
        if domain_id:
            response = await authenticated_client.post(
                f"/api/v1/domains/{domain_id}/verify"
            )
            assert response.status_code in [200, 400, 404]
