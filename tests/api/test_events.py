import pytest
import uuid


@pytest.mark.asyncio
async def test_create_event(client, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event_data = {
        "name": "Test Event",
        "description": "This is a test event.",
        "starts_at": "2026-01-01T10:00:00Z",
        "ends_at": "2026-01-02T12:00:00Z",
        "location": "Test Location",
        "capacity": 100
    }
    res = await client.post("/events/", json=event_data, headers=auth_header)
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == event_data["name"]
    assert data["description"] == event_data["description"]
    assert data["location"] == event_data["location"]
    assert data["capacity"] == event_data["capacity"]
    assert data["remaining_tickets"] == event_data["capacity"]
    assert data["organizer_id"] == test_admin["id"]
    

@pytest.mark.asyncio
async def test_create_event_unauthenticated(client):
    event_data = {
        "name": "Test Event2",
        "description": "This is a test event2.",
        "starts_at": "2026-01-01T10:00:00Z",
        "ends_at": "2026-01-02T12:00:00Z",
        "location": "Test Location",
        "capacity": 100
    }
    res = await client.post("/events/", json=event_data)
    assert res.status_code == 401
    

@pytest.mark.asyncio
async def test_create_event_unauthorized(client, test_user, get_auth_header):
    auth_header = await get_auth_header(test_user)
    event_data = {
        "name": "Test Event3",
        "description": "This is a test event3.",
        "starts_at": "2026-01-01T10:00:00Z",
        "ends_at": "2026-01-02T12:00:00Z",
        "location": "Test Location",
        "capacity": 100
    }
    res = await client.post("/events/", json=event_data, headers=auth_header)
    assert res.status_code == 403
    
    
@pytest.mark.asyncio
async def test_get_events(client):
    res = await client.get("/events/")
    assert res.status_code == 200
    

@pytest.mark.asyncio
async def test_get_event(client, test_event):
    event = test_event
    res = await client.get(f"/events/{event["id"]}")
    assert res.status_code == 200
    
    
@pytest.mark.asyncio
async def test_get_nonexistent_event(client):
    res = await client.get(f"/events/{uuid.uuid4()}")
    assert res.status_code == 404
    
    

@pytest.mark.asyncio
async def test_update_event(client, test_event, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event = test_event
    update_data = {
        "name": "Updated Title",
        "location": "New Location",
        "capacity": 10
    }
    res = await client.put(f"/events/{event["id"]}", json=update_data, headers=auth_header)
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Updated Title"
    assert data["description"] == "test"
    assert data["location"] == "New Location"
    assert data["capacity"] == 10
    assert data["remaining_tickets"] == 10
    
    
@pytest.mark.asyncio
async def test_update_event_unauthorized(client, test_event, test_user, get_auth_header):
    auth_header = await get_auth_header(test_user)
    event = test_event
    update_data = {
        "name": "Updated Title",
        "location": "New Location",
        "capacity": 10
    }
    res = await client.put(f"/events/{event["id"]}", json=update_data, headers=auth_header)
    assert res.status_code == 403
    

@pytest.mark.asyncio
async def test_update_event_nonexistent(client, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    update_data = {
        "name": "Updated Title",
        "location": "New Location",
        "capacity": 10
    }
    res = await client.put(f"/events/{uuid.uuid4()}", json=update_data, headers=auth_header)
    assert res.status_code == 404
    

@pytest.mark.asyncio
async def test_update_event_capacity_error(client, test_event_10tickets_sold, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event = test_event_10tickets_sold
    update_data = {
        "name": "Updated Title",
        "location": "New Location",
        "capacity": 1
    }
    res = await client.put(f"/events/{event["id"]}", json=update_data, headers=auth_header)
    assert res.status_code == 422
    assert res.json()["detail"] == "Capacity cannot be less than the number of tickets already sold"


@pytest.mark.asyncio
async def test_update_event_ends_before_starts(client, test_event, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event = test_event
    update_data = {
        "starts_at": "2026-01-02T10:00:00Z",
        "ends_at": "2026-01-01T12:00:00Z"
    }
    res = await client.put(f"/events/{event["id"]}", json=update_data, headers=auth_header)
    assert res.status_code == 422
    assert "Event start time must be before end time" in res.json()["detail"][0]["msg"]


@pytest.mark.asyncio
async def test_delete_event(client, test_event, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event = test_event
    res = await client.delete(f"/events/{event["id"]}", headers=auth_header)
    assert res.status_code == 200
    # Verify that the event is actually deleted
    res_get = await client.get(f"/events/{event["id"]}")
    assert res_get.status_code == 404
    

@pytest.mark.asyncio
async def test_delete_event_unauthorized(client, test_event, test_user, get_auth_header):
    auth_header = await get_auth_header(test_user)
    event = test_event
    res = await client.delete(f"/events/{event["id"]}", headers=auth_header)
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_delete_event_nonexistent(client, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    res = await client.delete(f"/events/{uuid.uuid4()}", headers=auth_header)
    assert res.status_code == 404
    
