from google_auth_oauthlib.flow import Flow

from app.core.config import settings

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
]


def create_flow(code_verifier: str = None) -> Flow:
    """
    Build a google-auth-oauthlib Flow.

    During /auth/login  → called with no arguments; the library generates a
                          fresh code_verifier automatically (PKCE).
    During /auth/callback → called with the code_verifier that was saved in
                            the session during /auth/login, so that
                            fetch_token() can satisfy Google's PKCE check.
    """
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )

    # Restore the PKCE verifier when we are inside the callback.
    # Without this the Flow created in /callback has no verifier, causing
    # Google to reject the token exchange with "Missing code verifier".
    if code_verifier:
        flow.code_verifier = code_verifier

    return flow