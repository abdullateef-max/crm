from fastapi import FastAPI, Request, Response
import os
from dotenv import load_dotenv

# Import our application modules
import ai_handler
import telegram_client

# Load environment variables from .env file
load_dotenv()

# Create the FastAPI app
app = FastAPI()

@app.get("/")
def read_root():
    """Root endpoint for health check."""
    return {"status": "alive"}

@app.post("/webhook/telegram")
async def handle_telegram_webhook(request: Request):
    """Handles incoming webhooks from Telegram, gets an AI response, and sends a reply."""
    payload = await request.json()

    chat_id, message_text = telegram_client.parse_message(payload)

    if chat_id is not None and message_text is not None:
        # If we have a valid message, process it
        ai_response = ai_handler.get_ai_response(message_text)
        telegram_client.send_message(chat_id=chat_id, text=ai_response)

    # Always return a 200 OK to Telegram to acknowledge receipt of the webhook
    return Response(status_code=200)
