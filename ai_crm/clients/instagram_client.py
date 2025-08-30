import os
import requests

# Instagram messaging uses the same Facebook Graph API
FACEBOOK_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")
GRAPH_API_URL = "https://graph.facebook.com/v13.0"

def get_user_profile(user_id: str) -> dict | None:
    """Gets user profile information from Facebook's Graph API."""
    if not FACEBOOK_PAGE_ACCESS_TOKEN:
        print("ERROR: FACEBOOK_PAGE_ACCESS_TOKEN not set.")
        return None

    params = {
        "fields": "name,profile_pic", # Instagram provides 'name'
        "access_token": FACEBOOK_PAGE_ACCESS_TOKEN,
    }
    try:
        response = requests.get(f"{GRAPH_API_URL}/{user_id}", params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error getting user profile for user_id {user_id}: {e}")
        return None


def parse_message(payload: dict) -> tuple[str, str, str] | tuple[None, None, None]:
    """Parses sender ID (IGSID) and message text from an Instagram webhook payload."""
    try:
        if payload.get("object") != "instagram":
            return None, None, None

        message_event = payload["entry"][0]["messaging"][0]
        sender_id = message_event["sender"]["id"]

        if "message" in message_event and "text" in message_event["message"]:
            text = message_event["message"]["text"]

            user_profile = get_user_profile(sender_id)
            display_name = user_profile.get("name", "N/A") if user_profile else "N/A"

            print(f"Parsed Instagram message from {display_name} (igsid {sender_id}): '{text}'")
            return sender_id, text, display_name
    except (KeyError, IndexError) as e:
        print(f"Could not parse Instagram message from payload: {payload}, error: {e}")

    return None, None, None


def send_message(recipient_id: str, text: str) -> bool:
    """Sends a text message to a given IGSID via the Instagram Messaging API."""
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
        print(f"Successfully sent Instagram message to recipient_id {recipient_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending message to Instagram: {e}, response: {response.text}")
        return False
