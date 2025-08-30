import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ai_crm.main import app
from ai_crm.database.database import get_db
from ai_crm.database.models import Base
from ai_crm.database import crud, models

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Dependency override to use the test database."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Apply the override to the app
app.dependency_overrides[get_db] = override_get_db

# Fixture to create a new database for each test function
@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)

# --- Test Cases ---

def test_telegram_webhook(db_session, mocker):
    """Tests the Telegram webhook endpoint."""
    mocker.patch("ai_crm.clients.telegram_client.send_message", return_value=True)
    payload = {
        "message": {
            "chat": {"id": 12345, "first_name": "John"},
            "text": "Hello from Telegram"
        }
    }
    response = client.post("/webhook/telegram", json=payload)
    assert response.status_code == 200

    contact = crud.get_contact_by_platform_id(db_session, "telegram", "12345")
    assert contact is not None
    assert contact.display_name == "John"
    assert len(contact.messages) == 2
    assert contact.messages[0].content == "Hello from Telegram"
    assert contact.messages[1].direction == "outgoing"

def test_facebook_webhook(db_session, mocker):
    """Tests the Facebook webhook endpoint."""
    mocker.patch("ai_crm.clients.facebook_client.get_user_profile", return_value={"first_name": "Mark", "last_name": "Zuck"})
    mocker.patch("ai_crm.clients.facebook_client.send_message", return_value=True)

    payload = {
        "object": "page",
        "entry": [{"messaging": [{"sender": {"id": "fb_user_1"}, "message": {"text": "Hello from Facebook"}}]}]
    }

    response = client.post("/webhook/facebook", json=payload)
    assert response.status_code == 200

    contact = crud.get_contact_by_platform_id(db_session, "facebook", "fb_user_1")
    assert contact is not None
    assert contact.display_name == "Mark Zuck"
    assert len(contact.messages) == 2

def test_instagram_webhook(db_session, mocker):
    """Tests the Instagram webhook endpoint."""
    mocker.patch("ai_crm.clients.instagram_client.get_user_profile", return_value={"name": "Insta Graham"})
    mocker.patch("ai_crm.clients.instagram_client.send_message", return_value=True)

    payload = {
        "object": "instagram",
        "entry": [{"messaging": [{"sender": {"id": "ig_user_1"}, "message": {"text": "Hello from Instagram"}}]}]
    }

    response = client.post("/webhook/instagram", json=payload)
    assert response.status_code == 200

    contact = crud.get_contact_by_platform_id(db_session, "instagram", "ig_user_1")
    assert contact is not None
    assert contact.display_name == "Insta Graham"
    assert len(contact.messages) == 2

def test_whatsapp_webhook(db_session, mocker):
    """Tests the WhatsApp webhook endpoint."""
    mocker.patch("ai_crm.clients.whatsapp_client.send_message", return_value=True)
    payload = {
        "object": "whatsapp_business_account",
        "entry": [{"changes": [{"value": {
            "messaging_product": "whatsapp",
            "contacts": [{"wa_id": "wa_user_1", "profile": {"name": "Brian"}}],
            "messages": [{"type": "text", "text": {"body": "Hello from WhatsApp"}}]
        }}]}]
    }

    response = client.post("/webhook/whatsapp", json=payload)
    assert response.status_code == 200

    contact = crud.get_contact_by_platform_id(db_session, "whatsapp", "wa_user_1")
    assert contact is not None
    assert contact.display_name == "Brian"
    assert len(contact.messages) == 2
