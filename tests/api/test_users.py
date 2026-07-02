import pytest
import uuid


@pytest.mark.asyncio
async def test_create_user(client):
    user_data = {
        "username": f"newuser_{uuid.uuid4()}",
        "email": f"newuser_{uuid.uuid4()}@example.com",
        "password": "newpassword"
    }
    res = await client.post("/users/", json=user_data)
    assert res.status_code == 201
    data = res.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "id" in data
    

@pytest.mark.asyncio
async def test_create_existing_user(client, test_user):
    user_data = {
        "username": test_user["username"],
        "email": test_user["email"],
        "password": "testpassword"
    }
    res = await client.post("/users/", json=user_data)
    assert res.status_code == 409
    assert res.json()["detail"] == "User already exists"
    
    
    

@pytest.mark.asyncio
async def test_get_me(client, test_user, get_auth_header):
    auth_header = await get_auth_header(test_user)
    res = await client.get("/users/me", headers=auth_header)
    assert res.status_code == 200
    data = res.json()
    assert data["username"] == test_user["username"]
    assert data["email"] == test_user["email"]
    

@pytest.mark.asyncio
async def test_get_me_unauthenticated(client):
    res = await client.get("/users/me")
    assert res.status_code == 401
    assert res.json()["detail"] == "Not authenticated"
    


@pytest.mark.asyncio
async def test_get_user_by_id(client, test_user):
    user_id = test_user["id"]
    res = await client.get(f"/users/{user_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["username"] == test_user["username"]
    assert data["email"] == test_user["email"]
    
    
@pytest.mark.asyncio
async def test_get_user_by_id_not_found(client):
    non_existent_id = str(uuid.uuid4())
    res = await client.get(f"/users/{non_existent_id}")
    assert res.status_code == 404
    assert res.json()["detail"] == "User not found"