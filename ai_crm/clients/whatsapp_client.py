import os
import requests
import json

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
GRAPH_API_URL = f"https://graph.facebook.com/v13.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"

def parse_message(payload: dict) -> tuple[str, str, str] | tuple[None, None, None]:
    """Parses user ID, name, and message text from a WhatsApp webhook payload."""
    try:
        # We only care about incoming text messages, not status updates
        if (
            "entry" not in payload
            or "changes" not in payload["entry"][0]
            or "value" not in payload["entry"][0]["changes"][0]
            or "messages" not in payload["entry"][0]["changes"][0]["value"]
        ):
            return None, None, None

        value = payload["entry"][0]["changes"][0]["value"]
        message_object = value["messages"][0]

        if message_object.get("type") != "text":
            # For now, we only handle simple text messages
            return None, None, None

        wa_id = value["contacts"][0]["wa_id"]
        name = value["contacts"][0]["profile"]["name"]
        text = message_object["text"]["body"]

        print(f"Parsed WhatsApp message from {name} ({wa_id}): '{text}'")
        return wa_id, text, name

    except (KeyError, IndexError) as e:
        print(f"Could not parse WhatsApp message from payload: {payload}, error: {e}")
        return None, None, None


def send_message(recipient_id: str, text: str) -> bool:
    """Sends a text message to a given WhatsApp ID."""
    if not WHATSAPP_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
        print("ERROR: Cannot send message, WhatsApp environment variables are not configured.")
        return False

    payload = {
        "messaging_product": "whatsapp",
        "to": recipient_id,
        "text": {"body": text},
    }
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(GRAPH_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        print(f"Successfully sent WhatsApp message to recipient_id {recipient_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to WhatsApp: {e}, response: {response.text}")
        return False
