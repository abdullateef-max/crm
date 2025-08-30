import os
import requests

FACEBOOK_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")
GRAPH_API_URL = "https://graph.facebook.com/v13.0" # Using a reasonably recent version

def get_user_profile(psid: str) -> dict | None:
    """Gets user profile information from Facebook's Graph API."""
    if not FACEBOOK_PAGE_ACCESS_TOKEN:
        print("ERROR: FACEBOOK_PAGE_ACCESS_TOKEN not set.")
        return None

    params = {
        "fields": "first_name,last_name",
        "access_token": FACEBOOK_PAGE_ACCESS_TOKEN,
    }
    try:
        response = requests.get(f"{GRAPH_API_URL}/{psid}", params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error getting user profile for psid {psid}: {e}")
        return None

def parse_message(payload: dict) -> tuple[str, str, str] | tuple[None, None, None]:
    """Parses sender ID and message text from a Facebook webhook payload."""
    try:
        message_event = payload["entry"][0]["messaging"][0]
        sender_id = message_event["sender"]["id"]

        if "message" in message_event and "text" in message_event["message"]:
            text = message_event["message"]["text"]

            user_profile = get_user_profile(sender_id)
            display_name = "N/A"
            if user_profile:
                display_name = f"{user_profile.get('first_name', '')} {user_profile.get('last_name', '')}".strip()

            print(f"Parsed message from {display_name} (psid {sender_id}): '{text}'")
            return sender_id, text, display_name
    except (KeyError, IndexError) as e:
        print(f"Could not parse Facebook message from payload: {payload}, error: {e}")

    return None, None, None


def send_message(recipient_id: str, text: str) -> bool:
    """Sends a text message to a given recipient ID via the Facebook Messenger Platform."""
    if not FACEBOOK_PAGE_ACCESS_TOKEN:
        print("ERROR: Cannot send message, FACEBOOK_PAGE_ACCESS_TOKEN is not configured.")
        return False

    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
        "messaging_type": "RESPONSE"
    }
    headers = {"Content-Type": "application/json"}
    params = {"access_token": FACEBOOK_PAGE_ACCESS_TOKEN}

    try:
        response = requests.post(f"{GRAPH_API_URL}/me/messages", json=payload, headers=headers, params=params)
        response.raise_for_status()
        print(f"Successfully sent message to recipient_id {recipient_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to Facebook: {e}, response: {response.text}")
        return False
