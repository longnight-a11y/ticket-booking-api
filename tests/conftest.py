import pytest
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from httpx import AsyncClient, ASGITransport
import uuid
import pytest_asyncio
from datetime import datetime, UTC

from app.db.database import Base, get_db
from app.main import app
from app.db.models import User, Event, Booking
from app.core.config_password import hash_password

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
engine = create_async_engine(TEST_DB_URL, echo=False)
TestingSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture(scope="function")
async def db_session():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    

@pytest_asyncio.fixture(scope="function")
async def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
    
    
@pytest_asyncio.fixture(scope="function")
async def test_user(client):
    user_data = {
        "username": f"testuser_{uuid.uuid4()}",
        "email": f"testuser_{uuid.uuid4()}@example.com",
        "password": "testpassword"
    }
    user = await client.post("/users/", json=user_data)
    return user.json()


@pytest_asyncio.fixture(scope="function")
async def test_admin(db_session):
    admin_data = User(
        id=uuid.uuid4(),
        username=f"adminuser_{uuid.uuid4()}",
        email=f"adminuser_{uuid.uuid4()}@example.com",
        password=hash_password("testpassword"),
        role="admin",
        is_active=True
    )
    db_session.add(admin_data)
    await db_session.commit()
    await db_session.refresh(admin_data)
    
    admin = {
        "id": str(admin_data.id),
        "username": admin_data.username,
        "email": admin_data.email,
        "role": admin_data.role.value,
    }
    return admin


@pytest_asyncio.fixture(scope="function")
async def test_dummy_user(client):
    user_data = {
        "username": f"dummyuser_{uuid.uuid4()}",
        "email": f"dummyuser_{uuid.uuid4()}@example.com",
        "password": "testpassword"
    }
    user = await client.post("/users/", json=user_data)
    return user.json()


@pytest_asyncio.fixture(scope="function")
async def get_auth_header(client):  # This can be used by only test_user fixture, not test_dummy_user
    async def _get_auth_header(user):
        response = await client.post("/auth/login", data={"username": user["username"], "password": "testpassword"})
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return _get_auth_header


@pytest_asyncio.fixture(scope="function")
async def test_event(client, test_admin, get_auth_header):
    auth_header = await get_auth_header(test_admin)
    event_data = {
        "name": "Test",
        "description": "test",
        "starts_at": "2056-01-01T10:00:00Z",
        "ends_at": "2056-01-02T12:00:00Z",
        "location": "Test",
        "capacity": 100
    }
    res = await client.post("/events/", json=event_data, headers=auth_header)
    return res.json()


@pytest_asyncio.fixture(scope="function")
async def test_event_10tickets_sold(db_session, test_admin):
    organizer_id = uuid.UUID(test_admin["id"])
    event_data = Event(
        id=uuid.uuid4(),
        name=f"TestEvent_{uuid.uuid4()}",
        description="test",
        starts_at=datetime(2056, 1, 1, 10, 0, tzinfo=UTC),
        ends_at=datetime(2056, 1, 2, 12, 0, tzinfo=UTC),
        location="Test",
        capacity=100,
        remaining_tickets=90,
        created_at=datetime(2025, 12, 2, 12, 0, tzinfo=UTC),
        organizer_id=organizer_id
    )
    db_session.add(event_data)
    await db_session.commit()
    await db_session.refresh(event_data)
    
    event = {
        "remaining_tickets": 90,
        "id": str(event_data.id),
        "organizer_id": organizer_id,
        "created_at": event_data.created_at
    }
    return event


