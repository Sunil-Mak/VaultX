"""Run once from the VaultX folder: python encrypt_existing.py"""
from pathlib import Path

from app import create_app
from app.documents.crypto import cipher, encrypt_file
from app.models import Document

app = create_app()
with app.app_context():
    cipher()  # fail early if key is missing
    done = 0
    for doc in Document.query.all():
        path = Path(app.config["UPLOAD_FOLDER"]) / doc.filename
        if path.is_file():
            done += encrypt_file(path)
    print(f"Encrypted {done} file(s).")