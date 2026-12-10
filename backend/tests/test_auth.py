import time
import uuid

from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.routers import auth as auth_router
from app.services.auth import (
    GoogleIdentity,
    create_session_token,
    verify_session_token,
)


def test_session_token_roundtrip_and_tamper_rejection():
    secret = "unit-test-secret"
    tok = create_session_token("user-123", secret, max_age_seconds=3600)
    assert verify_session_token(tok, secret) == "user-123"

    # Wrong secret must fail
    assert verify_session_token(tok, "wrong-secret") is None

    # Tampered payload must fail
    payload, sig = tok.split(".")
    assert verify_session_token(f"{payload}x.{sig}", secret) is None

    # Expired token must fail
    expired = create_session_token("user-123", secret, max_age_seconds=-10)
    assert verify_session_token(expired, secret) is None


def test_google_login_claims_and_merges_guest_progress(monkeypatch):
    unique = uuid.uuid4().hex[:8]
    fake_identity = GoogleIdentity(
        sub=f"google-sub-{unique}",
        email=f"ada.{unique}@example.com",
        name="Ada Lovelace",
        avatar_url="https://example.com/ada.png",
    )

    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-google-client-id.apps.googleusercontent.com")
    monkeypatch.setenv("GA_MEASUREMENT_ID", "G-TEST123456")
    get_settings.cache_clear()
    monkeypatch.setattr(
        auth_router,
        "verify_google_id_token",
        lambda credential, client_id: fake_identity,
    )

    try:
        with TestClient(app) as client:
            cfg = client.get("/api/auth/config")
            assert cfg.status_code == 200
            assert cfg.json() == {
                "google_enabled": True,
                "google_client_id": "test-google-client-id.apps.googleusercontent.com",
                "ga_measurement_id": "G-TEST123456",
            }

            # Initially unauthenticated
            me0 = client.get("/api/auth/me").json()
            assert me0["authenticated"] is False

            # 1. Guest marks a concept as known before signing in
            guest1 = client.post("/api/learners", json={"display_name": "Explorer"}).json()
            guest1_token = guest1["share_token"]
            client.put(
                f"/api/learners/{guest1_token}/mastery",
                json={
                    "updates": [
                        {"concept_id": "fractions-ratios", "status": "known"},
                    ]
                },
            )

            # 2. Sign in with Google -> claims guest1 profile & sets HttpOnly cookie
            login1 = client.post(
                "/api/auth/google",
                json={
                    "credential": "fake-valid-google-jwt-token",
                    "guest_share_token": guest1_token,
                },
            )
            assert login1.status_code == 200
            data1 = login1.json()
            assert data1["user"]["email"] == fake_identity.email
            assert data1["user"]["name"] == "Ada Lovelace"
            assert data1["profile"]["share_token"] == guest1_token
            assert data1["profile"]["mastery"]["fractions-ratios"] == "known"
            assert data1["merged_count"] == 1

            # 3. Cookie persists session on /api/auth/me
            me1 = client.get("/api/auth/me").json()
            assert me1["authenticated"] is True
            assert me1["user"]["email"] == fake_identity.email
            assert me1["profile"]["share_token"] == guest1_token

            # 4. Logout clears cookie
            out = client.post("/api/auth/logout")
            assert out.status_code == 200
            me2 = client.get("/api/auth/me").json()
            assert me2["authenticated"] is False

            # 5. Returning user signs in from another browser with a new guest profile:
            #    new mastery is merged, existing "known" is never downgraded to "familiar"
            guest2 = client.post("/api/learners", json={"display_name": "Explorer"}).json()
            guest2_token = guest2["share_token"]
            client.put(
                f"/api/learners/{guest2_token}/mastery",
                json={
                    "updates": [
                        {"concept_id": "fractions-ratios", "status": "familiar"},
                        {"concept_id": "linear-equations", "status": "known"},
                    ]
                },
            )

            login2 = client.post(
                "/api/auth/google",
                json={
                    "credential": "fake-valid-google-jwt-token",
                    "guest_share_token": guest2_token,
                },
            )
            assert login2.status_code == 200
            data2 = login2.json()
            assert data2["profile"]["share_token"] == guest1_token
            assert data2["profile"]["mastery"]["fractions-ratios"] == "known"
            assert data2["profile"]["mastery"]["linear-equations"] == "known"
            assert data2["merged_count"] == 1
    finally:
        get_settings.cache_clear()
