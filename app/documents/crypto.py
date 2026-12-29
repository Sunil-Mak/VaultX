"""AES-256-GCM encryption for uploaded files."""
import os
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MARK = b"VXAES1"  # header that marks an encrypted file


def cipher():
    key = os.environ.get("FILE_KEY", "")
    if len(key) != 64:
        raise RuntimeError("FILE_KEY in .env must be 64 hex characters")
    return AESGCM(bytes.fromhex(key))


def encrypt_file(path):
    path = Path(path)
    data = path.read_bytes()
    if data.startswith(MARK):
        return False
    nonce = os.urandom(12)
    temp = path.with_name(path.name + ".tmp")
    temp.write_bytes(MARK + nonce + cipher().encrypt(nonce, data, MARK))
    temp.replace(path)  # original stays intact until new copy is complete
    return True


def read_file(path):
    data = Path(path).read_bytes()
    if not data.startswith(MARK):
        return data  # uploaded before encryption was added
    start = len(MARK)
    return cipher().decrypt(data[start:start + 12], data[start + 12:], MARK)