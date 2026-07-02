import pytest


@pytest.mark.asyncio
async def test_book_event(client, test_event, test_user, get_auth_header):
    auth_header = await get_auth_header(test_user)
    event = test_event
    res = await client.post(f"/events/{event['id']}/book", headers=auth_header)
    assert res.status_code == 201
    data = res.json()
    assert data["message"] == "Ticket booked successfully!"
    
    
# ここまでは正常！！次回はtest_book_event_not_enough_ticketsから！！
# assert res.status_code == 409
# "No tickets available"