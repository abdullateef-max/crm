import os
import requests

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    print("WARNING: TELEGRAM_BOT_TOKEN environment variable not set.")

TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def parse_message(payload: dict) -> tuple[int, str, str] | tuple[None, None, None]:
    """
    Parses the chat ID, message text, and user's first name from a Telegram webhook payload.
    """
    try:
        chat_id = payload["message"]["chat"]["id"]
        text = payload["message"]["text"]
        first_name = payload["message"]["chat"].get("first_name", "N/A")
        print(f"Parsed message from {first_name} (chat_id {chat_id}): '{text}'")
        return chat_id, text, first_name
    except KeyError:
        print(f"Could not parse Telegram message from payload: {payload}")
        return None, None, None


def send_message(chat_id: int, text: str) -> bool:
    """
    Sends a text message to a given chat ID via the Telegram Bot API.
    """
    if not TELEGRAM_BOT_TOKEN:
        print("ERROR: Cannot send message, TELEGRAM_BOT_TOKEN is not configured.")
        return False

    send_url = f"{TELEGRAM_API_URL}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    try:
        response = requests.post(send_url, json=payload)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
        print(f"Successfully sent message to chat_id {chat_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to Telegram: {e}")
        return False
