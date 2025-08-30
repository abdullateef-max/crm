from fastapi import FastAPI, Request, Response, Depends
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# Import our application modules
from . import ai_handler
from .clients import telegram_client, facebook_client, instagram_client, whatsapp_client
from .database import crud, models, database

# Create database tables on startup
models.Base.metadata.create_all(bind=database.engine)

# Load environment variables from .env file
load_dotenv()

# Create the FastAPI app
app = FastAPI()

@app.get("/")
def read_root():
    """Root endpoint for health check."""
    return {"status": "alive"}

@app.post("/webhook/telegram")
async def handle_telegram_webhook(request: Request, db: Session = Depends(database.get_db)):
    """Handles incoming webhooks from Telegram, saves messages, and sends a reply."""
    payload = await request.json()

    # Parse the message to get user info and message text
    parsed_data = telegram_client.parse_message(payload)
    if not parsed_data:
        # If parsing fails, acknowledge the webhook and exit
        return Response(status_code=200)

    chat_id, message_text, first_name = parsed_data

    # Get or create the contact in the database
    contact = crud.get_or_create_contact(
        db, platform="telegram", platform_user_id=str(chat_id), display_name=first_name
    )

    # Save the incoming message to the database
    crud.create_message(db, contact_id=contact.id, content=message_text, direction="incoming")

    # Get a response from the AI
    ai_response = ai_handler.get_ai_response(message_text)

    # Send the response back to the user
    if telegram_client.send_message(chat_id=chat_id, text=ai_response):
        # Save the outgoing message to the database only if it was sent successfully
        crud.create_message(db, contact_id=contact.id, content=ai_response, direction="outgoing")

    # Always return a 200 OK to Telegram
    return Response(status_code=200)


@app.get("/webhook/facebook")
def verify_facebook_webhook(request: Request):
    """Verifies the Facebook webhook subscription."""
    VERIFY_TOKEN = os.getenv("FACEBOOK_VERIFY_TOKEN")

    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            return Response(content=challenge, status_code=200)
        else:
            return Response(status_code=403)

@app.post("/webhook/facebook")
async def handle_facebook_webhook(request: Request, db: Session = Depends(database.get_db)):
    """Handles incoming webhooks from Facebook Messenger."""
    payload = await request.json()

    # Parse the message to get user info and message text
    parsed_data = facebook_client.parse_message(payload)
    if not parsed_data:
        return Response(status_code=200)

    sender_id, message_text, display_name = parsed_data

    # Get or create the contact in the database
    contact = crud.get_or_create_contact(
        db, platform="facebook", platform_user_id=sender_id, display_name=display_name
    )

    # Save the incoming message
    crud.create_message(db, contact_id=contact.id, content=message_text, direction="incoming")

    # Get AI response
    ai_response = ai_handler.get_ai_response(message_text)

    # Send reply and save the outgoing message
    if facebook_client.send_message(recipient_id=sender_id, text=ai_response):
        crud.create_message(db, contact_id=contact.id, content=ai_response, direction="outgoing")

    return Response(status_code=200)


@app.post("/webhook/whatsapp")
async def handle_whatsapp_webhook(request: Request, db: Session = Depends(database.get_db)):
    """Handles incoming webhooks from WhatsApp."""
    payload = await request.json()

    # WhatsApp webhook verification is handled by the /webhook/facebook endpoint

    parsed_data = whatsapp_client.parse_message(payload)
    if not parsed_data:
        return Response(status_code=200)

    wa_id, message_text, display_name = parsed_data

    contact = crud.get_or_create_contact(
        db, platform="whatsapp", platform_user_id=wa_id, display_name=display_name
    )

    crud.create_message(db, contact_id=contact.id, content=message_text, direction="incoming")

    ai_response = ai_handler.get_ai_response(message_text)

    if whatsapp_client.send_message(recipient_id=wa_id, text=ai_response):
        crud.create_message(db, contact_id=contact.id, content=ai_response, direction="outgoing")

    return Response(status_code=200)


@app.post("/webhook/instagram")
async def handle_instagram_webhook(request: Request, db: Session = Depends(database.get_db)):
    """Handles incoming webhooks from Instagram."""
    payload = await request.json()

    # The verification for Instagram webhooks is the same as Facebook's,
    # so we only need to handle the POST requests with message data.

    parsed_data = instagram_client.parse_message(payload)
    if not parsed_data:
        return Response(status_code=200)

    sender_id, message_text, display_name = parsed_data

    contact = crud.get_or_create_contact(
        db, platform="instagram", platform_user_id=sender_id, display_name=display_name
    )

    crud.create_message(db, contact_id=contact.id, content=message_text, direction="incoming")

    ai_response = ai_handler.get_ai_response(message_text)

    if instagram_client.send_message(recipient_id=sender_id, text=ai_response):
        crud.create_message(db, contact_id=contact.id, content=ai_response, direction="outgoing")

    return Response(status_code=200)
