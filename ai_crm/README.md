# AI-Powered Multi-Platform CRM

This project is a simple, AI-powered CRM that integrates with multiple messaging platforms to provide automated responses. It's built with FastAPI and uses a PostgreSQL database to store conversations.

## Features

- **Multi-Platform Support:** Integrates with:
  - Telegram
  - Facebook Messenger
  - Instagram
  - WhatsApp
- **AI-Powered Responses:** Uses a simple AI handler to generate and send replies (currently a placeholder).
- **Persistent Storage:** All conversations are stored in a PostgreSQL database.
- **Scalable Design:** The project is structured to easily add new messaging clients.
- **Tested:** Includes a full test suite using `pytest`.

## Project Structure

```
ai_crm/
├── clients/              # Logic for each messaging platform
│   ├── facebook_client.py
│   ├── instagram_client.py
│   ├── telegram_client.py
│   └── whatsapp_client.py
├── database/             # SQLAlchemy database setup
│   ├── crud.py
│   ├── database.py
│   └── models.py
├── .env.example          # Example environment variables
├── ai_handler.py         # Placeholder for AI logic
├── main.py               # Main FastAPI application
├── README.md             # This file
├── requirements.txt      # Python dependencies
└── test_app.py           # Pytest test suite
```

## Setup and Installation

### 1. Clone the Repository

```bash
git clone <repository_url>
cd <repository_directory>/ai_crm
```

### 2. Create a Virtual Environment

It's recommended to use a virtual environment.

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Copy the `.env.example` file to `.env` and fill in the required values.

```bash
cp .env.example .env
```

You will need to fill in the following variables in the `.env` file:

- `TELEGRAM_BOT_TOKEN`
- `FACEBOOK_PAGE_ACCESS_TOKEN`
- `FACEBOOK_VERIFY_TOKEN` (this is a string you create yourself)
- `WHATSAPP_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `DATABASE_URL` (e.g., `postgresql://user:password@localhost:5432/crm_db`)

### 5. Set Up PostgreSQL

Ensure you have a running PostgreSQL server and create a database for this project.

## Running the Application

To run the web server, use `uvicorn`:

```bash
uvicorn main:app --reload --app-dir ai_crm
```

The `--app-dir ai_crm` argument is important because it tells uvicorn to run the app from within the `ai_crm` directory, which makes the relative imports work correctly.

The application will be available at `http://127.0.0.1:8000`.

## Running Tests

To run the test suite, use `pytest` from the root directory of the project:

```bash
PYTHONPATH=. pytest ai_crm/test_app.py
```

This will run all the tests in `test_app.py` using an in-memory SQLite database.
