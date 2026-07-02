import pytest

@pytest.mark.asyncio
async def test_successful_login(client, test_user):
    res = await client.post("/auth/login", data={"username": test_user["username"], "password": "testpassword"})
    assert res.status_code == 200
    assert "access_token" in res.json()
    
@pytest.mark.asyncio
async def test_nonexistent_user(client):
    res = await client.post("/auth/login", data={"username": "nonexsistent", "password": "nonexistent"})
    assert res.status_code == 401
    
@pytest.mark.asyncio
async def test_wrong_pass(client, test_user):
    res = await client.post("/auth/login", data={"username": test_user["username"], "password": "wrongpass"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid username or password"