from datetime import datetime, timedelta

import requests
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user_email
from app.models.google_token import GoogleToken
from app.models.user import User
from app.services.google_auth import create_flow

router = APIRouter(prefix="/auth", tags=["Authentication"])


# --------------------------------------------------------------------------- #
# DELETE /auth/disconnect                                                      #
# --------------------------------------------------------------------------- #

@router.delete("/disconnect")
def disconnect(
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Disconnect the currently connected Google account:

    1. Revoke the access token at Google's OAuth revocation endpoint so the
       token can no longer be used externally.
    2. Hard-delete the stored token row from the database.
    3. Return a success response.

    **Errors**
    - `401` if no Google account is connected (raised by the dependency).
    - `404` if the token row cannot be found (should not normally happen).
    """
    # ---------------------------------------------------------------------- #
    # 1. Look up the stored token                                             #
    # ---------------------------------------------------------------------- #
    token = (
        db.query(GoogleToken)
        .filter(GoogleToken.google_email == user_email)
        .first()
    )

    if not token:
        raise HTTPException(
            status_code=404,
            detail=f"No connected Google account found for '{user_email}'.",
        )

    # ---------------------------------------------------------------------- #
    # 2. Revoke the token at Google                                           #
    #    We attempt to revoke the access_token; if that fails we try the      #
    #    refresh_token.  Either way, we still delete locally so the user is   #
    #    always disconnected from our side.                                   #
    # ---------------------------------------------------------------------- #
    revocation_errors = []
    for tok in filter(None, [token.access_token, token.refresh_token]):
        resp = requests.post(
            "https://oauth2.googleapis.com/revoke",
            params={"token": tok},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        if resp.status_code == 200:
            break  # Successfully revoked — no need to try the other token
        revocation_errors.append(resp.status_code)

    # ---------------------------------------------------------------------- #
    # 3. Delete the token from the local database                             #
    # ---------------------------------------------------------------------- #
    db.delete(token)
    db.commit()

    # ---------------------------------------------------------------------- #
    # 4. Respond                                                              #
    # ---------------------------------------------------------------------- #
    if revocation_errors and all(c != 200 for c in revocation_errors):
        # Token was already revoked on Google's side, or another transient
        # error — we still succeeded locally.
        return {
            "message": (
                "Google account disconnected locally. "
                "The token may have already been revoked on Google's side."
            ),
            "email": user_email,
        }

    return {
        "message": "Google account disconnected successfully.",
        "email": user_email,
    }


# --------------------------------------------------------------------------- #
# GET /auth/status                                                             #
# --------------------------------------------------------------------------- #

@router.get("/status")
def get_status(
    db: Session = Depends(get_db)
):
    """
    Check if a Google account is currently connected to the application.
    """
    token = db.query(GoogleToken).first()
    
    if token:
        return {
            "connected": True,
            "email": token.google_email,
            "scopes": token.scopes.split(",") if token.scopes else []
        }
    
    return {
        "connected": False
    }


@router.get("/login")
def login(request: Request):
    """
    Step 1 of OAuth 2.0 + PKCE.

    - Creates a fresh Flow (google-auth-oauthlib auto-generates a
      code_verifier when code_challenge_method is specified).
    - Saves both `oauth_state` and `code_verifier` in the signed session
      cookie so they survive across the redirect to Google and back.
    """
    flow = create_flow()

    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        # Tell google-auth-oauthlib to use PKCE.
        # The library will populate flow.code_verifier automatically.
        code_challenge_method="S256",
    )

    # Persist the PKCE verifier and anti-CSRF state in the session.
    # SessionMiddleware encrypts this in a signed cookie using SECRET_KEY.
    request.session["oauth_state"] = state
    request.session["code_verifier"] = flow.code_verifier

    return RedirectResponse(authorization_url)


@router.get("/callback")
def callback(request: Request, db: Session = Depends(get_db)):
    """
    Step 2 of OAuth 2.0 + PKCE.

    - Reads `code_verifier` and `oauth_state` from the session.
    - Passes the verifier to create_flow() so the reconstructed Flow has
      the same PKCE state as the one used in /auth/login.
    - Passes the saved state to fetch_token() for anti-CSRF validation.
    """
    # --- Restore PKCE state from session ---
    code_verifier = request.session.get("code_verifier")
    saved_state = request.session.get("oauth_state")

    if not code_verifier or not saved_state:
        raise HTTPException(
            status_code=400,
            detail="OAuth session expired or missing. Please restart the login flow."
        )

    # Rebuild the flow with the original code_verifier so Google accepts it.
    flow = create_flow(code_verifier=code_verifier)

    # Exchange the authorization code for tokens.
    # Passing `state` lets oauthlib verify it matches the value in the
    # callback URL, protecting against CSRF attacks.
    flow.fetch_token(
        authorization_response=str(request.url),
        state=saved_state,
    )

    # Clean up session entries — they are single-use.
    request.session.pop("code_verifier", None)
    request.session.pop("oauth_state", None)

    credentials = flow.credentials

    print("=" * 60)
    print("ACCESS TOKEN:", credentials.token)
    print("REFRESH TOKEN:", credentials.refresh_token)
    print("EXPIRY:", credentials.expiry)
    print("SCOPES:", credentials.scopes)
    print("=" * 60)

    user_info = requests.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={
            "Authorization": f"Bearer {credentials.token}"
        }
    ).json()

    print("=" * 60)
    print("USER INFO RESPONSE")
    print(user_info)
    print("=" * 60)

    email = user_info["email"]
    name = user_info.get("name", "")

    user = db.query(User).filter(User.email == email).first()

    if not user:
        user = User(
            email=email,
            name=name
        )
        db.add(user)
        db.commit()
        print("Saving to database...")
        db.refresh(user)

    token = db.query(GoogleToken).filter(
        GoogleToken.user_id == user.id
    ).first()

    expiry = credentials.expiry

    if token:
        token.access_token = credentials.token
        token.refresh_token = credentials.refresh_token
        token.token_expiry = expiry
        token.google_email = email
        token.scopes = ",".join(credentials.scopes)
    else:
        token = GoogleToken(
            user_id=user.id,
            google_email=email,
            access_token=credentials.token,
            refresh_token=credentials.refresh_token,
            token_expiry=expiry,
            scopes=",".join(credentials.scopes),
        )

        db.add(token)

    db.commit()

    return {
        "message": "Google account connected successfully",
        "email": email
    }