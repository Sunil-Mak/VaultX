# VaultX

A Flask web app to store, organise and share personal documents.

## Features

- Sign up with email code verification, or sign in with Google
- Password reset by email code
- Uploaded files encrypted on disk with AES-256-GCM
- OCR text extraction and AI summaries (Gemini)
- AI assistant that answers questions about a chosen document
- Search, categories and document preview
- Expiring share links with QR code
- CSRF protection and limits on repeated login attempts
- Dark and light theme

## Requirements

- Python 3
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [Poppler](https://poppler.freedesktop.org/) (for reading PDF files)

## Setup

```bash
git clone <your-repository-url>
cd VaultX
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

| Name | Value |
|---|---|
| `SECRET_KEY` | Long random string |
| `FILE_KEY` | 64 hex characters |
| `GEMINI_API_KEY` | From Google AI Studio |
| `GOOGLE_CLIENT_ID` | OAuth web client ID |
| `GOOGLE_CLIENT_SECRET` | OAuth web client secret |
| `MAIL_USERNAME` | Gmail address that sends codes |
| `MAIL_PASSWORD` | Gmail app password |

Generate each random key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Add this redirect URI to the Google OAuth client:
`http://127.0.0.1:5000/login/google/callback`

## Run

```bash
python run.py
```

Open `http://127.0.0.1:5000`.

## Security notes

- Keep `FILE_KEY` backed up. Without it, uploaded files cannot be opened.
- Extracted text and AI summaries are **not** encrypted in the database.
- Document text is sent to Google Gemini for analysis and questions.
- Anyone who has a share link can download that file until it expires.
- This is a learning project. `run.py` starts Flask in debug mode: do not expose it to the internet.

## Screenshots

Add images to `docs/` and link them here.
## ✅ Completed Features

- User Authentication
- Dashboard
- Secure Upload
- OCR Text Extraction
- Download Documents
- Delete Documents
- Edit Document Details
- User-specific Storage
- SQLite Database
- Dark UI


