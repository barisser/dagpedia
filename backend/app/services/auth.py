import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token


@dataclass
class GoogleIdentity:
    sub: str
    email: str
    name: str
    avatar_url: str | None = None


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_session_token(user_id: str, secret: str, max_age_seconds: int) -> str:
    payload = {
        "uid": user_id,
        "exp": int(time.time()) + max_age_seconds,
    }
    encoded_payload = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    sig = hmac.new(
        secret.encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{encoded_payload}.{_b64url_encode(sig)}"


def verify_session_token(token: str, secret: str) -> str | None:
    if not token or "." not in token:
        return None
    parts = token.split(".", 1)
    if len(parts) != 2:
        return None
    encoded_payload, encoded_sig = parts
    expected_sig = hmac.new(
        secret.encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256,
    ).digest()
    try:
        provided_sig = _b64url_decode(encoded_sig)
    except Exception:
        return None
    if not hmac.compare_digest(provided_sig, expected_sig):
        return None
    try:
        payload = json.loads(_b64url_decode(encoded_payload).decode("utf-8"))
    except Exception:
        return None
    uid = payload.get("uid")
    exp = payload.get("exp")
    if not isinstance(uid, str) or not isinstance(exp, int):
        return None
    if exp < int(time.time()):
        return None
    return uid


def verify_google_id_token(credential: str, google_client_id: str) -> GoogleIdentity:
    """Verify a Google Identity Services ID token (JWT) against Google's public keys."""
    if not google_client_id:
        raise ValueError("Google Sign-In is not configured on this server (missing GOOGLE_CLIENT_ID).")

    info = google_id_token.verify_oauth2_token(
        credential,
        google_requests.Request(),
        google_client_id,
    )
    if info.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
        raise ValueError("Invalid Google token issuer.")
    if not info.get("email_verified", False):
        raise ValueError("Google account email is not verified.")

    sub = str(info.get("sub") or "").strip()
    email = str(info.get("email") or "").strip().lower()
    if not sub or not email:
        raise ValueError("Google token is missing subject or email.")

    name = str(info.get("name") or email.split("@")[0]).strip()
    avatar_url = info.get("picture")
    return GoogleIdentity(
        sub=sub,
        email=email,
        name=name,
        avatar_url=str(avatar_url) if avatar_url else None,
    )
