from fastapi import HTTPException

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from sqlalchemy.orm import Session

from app.models.google_token import GoogleToken
from app.core.config import settings


SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
]


def get_google_credentials(db: Session, user_email: str) -> Credentials:
    """
    Retrieve stored credentials for *user_email*, refresh the access token
    if it has expired, and persist the new token back to the database.

    Raises HTTPException (401) if:
        - no token row exists for the user
        - the refresh token is expired or has been revoked by Google
    """
    token = (
        db.query(GoogleToken)
        .filter(GoogleToken.google_email == user_email)
        .first()
    )

    if not token:
        raise HTTPException(
            status_code=404,
            detail="Google account not connected. Please visit GET /auth/login.",
        )

    creds = Credentials(
        token=token.access_token,
        refresh_token=token.refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        scopes=SCOPES,
        expiry=token.token_expiry,
    )

    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())

            # Persist the new access token (and possibly a rotated refresh
            # token) back to the database immediately.
            token.access_token = creds.token
            token.refresh_token = creds.refresh_token
            token.token_expiry = creds.expiry

            db.commit()

        except Exception as exc:
            # Import here to avoid a circular dependency at module load time.
            from app.core.exceptions import handle_google_api_error
            handle_google_api_error(exc)

    return creds