from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import LearnerMastery, LearnerProfile, UserAccount, utcnow
from app.routers.learners import _build_learner_out
from app.schemas import (
    AuthConfigOut,
    AuthLoginResponse,
    AuthSessionOut,
    GoogleLoginRequest,
    UserOut,
)
from app.services.auth import (
    create_session_token,
    verify_google_id_token,
    verify_session_token,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

_MASTERY_RANK = {"unknown": 0, "familiar": 1, "known": 2}


def _to_user_out(user: UserAccount) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        name=user.name,
        avatar_url=user.avatar_url,
        learner_share_token=user.learner_profile.share_token,
    )


def _get_current_user(request: Request, db: Session) -> UserAccount | None:
    settings = get_settings()
    raw_cookie = request.cookies.get(settings.session_cookie_name)
    if not raw_cookie:
        return None
    user_id = verify_session_token(raw_cookie, settings.auth_secret_key)
    if not user_id:
        return None
    return db.query(UserAccount).filter(UserAccount.id == user_id).first()


def _merge_guest_mastery(
    db: Session,
    target_profile: LearnerProfile,
    guest_profile: LearnerProfile,
) -> int:
    """Merge non-unknown mastery records from an unowned guest profile into target_profile.

    Only upgrades mastery (unknown -> familiar -> known), never downgrades existing progress.
    """
    existing = {rec.concept_id: rec for rec in target_profile.mastery_records}
    merged = 0
    for rec in guest_profile.mastery_records:
        guest_rank = _MASTERY_RANK.get(rec.status, 0)
        if guest_rank == 0:
            continue
        curr = existing.get(rec.concept_id)
        if curr is None:
            new_rec = LearnerMastery(
                learner_id=target_profile.id,
                concept_id=rec.concept_id,
                status=rec.status,
                source=rec.source,
            )
            db.add(new_rec)
            existing[rec.concept_id] = new_rec
            merged += 1
        elif guest_rank > _MASTERY_RANK.get(curr.status, 0):
            curr.status = rec.status
            curr.source = rec.source
            merged += 1
    return merged


def _set_session_cookie(response: Response, user_id: str) -> None:
    settings = get_settings()
    max_age = settings.session_max_age_days * 24 * 60 * 60
    token = create_session_token(user_id, settings.auth_secret_key, max_age)
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=max_age,
        httponly=True,
        samesite="lax",
        secure=settings.session_cookie_secure,
        path="/",
    )


@router.get("/config", response_model=AuthConfigOut)
def get_auth_config():
    settings = get_settings()
    client_id = settings.google_client_id.strip()
    ga_id = settings.ga_measurement_id.strip()
    return AuthConfigOut(
        google_enabled=bool(client_id),
        google_client_id=client_id or None,
        ga_measurement_id=ga_id or None,
    )


@router.get("/me", response_model=AuthSessionOut)
def get_me(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user(request, db)
    if not user:
        return AuthSessionOut(authenticated=False, user=None, profile=None)
    return AuthSessionOut(
        authenticated=True,
        user=_to_user_out(user),
        profile=_build_learner_out(db, user.learner_profile),
    )


@router.post("/google", response_model=AuthLoginResponse)
def login_with_google(
    payload: GoogleLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    settings = get_settings()
    client_id = settings.google_client_id.strip()
    if not client_id:
        raise HTTPException(
            status_code=503,
            detail="Google Sign-In is not configured. Set GOOGLE_CLIENT_ID on the server.",
        )

    try:
        identity = verify_google_id_token(payload.credential, client_id)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Invalid Google credential: {exc}") from exc

    # Look up optional unowned guest profile to claim or merge
    guest_profile: LearnerProfile | None = None
    if payload.guest_share_token:
        candidate = (
            db.query(LearnerProfile)
            .filter(LearnerProfile.share_token == payload.guest_share_token.strip())
            .first()
        )
        if candidate and candidate.user_account is None:
            guest_profile = candidate

    user = (
        db.query(UserAccount)
        .filter(
            (UserAccount.google_sub == identity.sub)
            | (UserAccount.email == identity.email)
        )
        .first()
    )

    merged_count = 0
    if user is None:
        if guest_profile is not None:
            profile = guest_profile
            if not profile.display_name or profile.display_name == "Explorer":
                profile.display_name = identity.name
            merged_count = sum(
                1 for r in profile.mastery_records if r.status in ("known", "familiar")
            )
        else:
            profile = LearnerProfile(display_name=identity.name)
            db.add(profile)
            db.flush()

        user = UserAccount(
            google_sub=identity.sub,
            email=identity.email,
            name=identity.name,
            avatar_url=identity.avatar_url,
            learner_profile_id=profile.id,
            last_login_at=utcnow(),
        )
        db.add(user)
    else:
        user.google_sub = identity.sub
        user.email = identity.email
        user.name = identity.name
        user.avatar_url = identity.avatar_url
        user.last_login_at = utcnow()
        if user.learner_profile.display_name == "Explorer":
            user.learner_profile.display_name = identity.name
        if guest_profile is not None and guest_profile.id != user.learner_profile_id:
            merged_count = _merge_guest_mastery(db, user.learner_profile, guest_profile)

    db.commit()
    db.refresh(user)
    db.refresh(user.learner_profile)

    _set_session_cookie(response, user.id)

    return AuthLoginResponse(
        user=_to_user_out(user),
        profile=_build_learner_out(db, user.learner_profile),
        merged_count=merged_count,
    )


@router.post("/logout")
def logout(response: Response):
    settings = get_settings()
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        httponly=True,
        samesite="lax",
        secure=settings.session_cookie_secure,
    )
    return {"status": "ok"}
