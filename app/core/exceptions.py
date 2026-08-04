"""
Centralised error-handling helpers for Google API calls.

Usage in any service:
    from app.core.exceptions import handle_google_api_error
    try:
        ...google api call...
    except Exception as exc:
        handle_google_api_error(exc)
"""

from fastapi import HTTPException
from googleapiclient.errors import HttpError


def handle_google_api_error(exc: Exception) -> None:
    """
    Translate googleapiclient / google-auth exceptions into FastAPI
    HTTPExceptions with meaningful messages.

    Always raises — never returns normally.
    """

    # ------------------------------------------------------------------ #
    # google-auth errors (token refresh failures, revoked authorisation)  #
    # ------------------------------------------------------------------ #
    exc_type = type(exc).__name__
    exc_module = type(exc).__module__

    # google.auth.exceptions.RefreshError  →  refresh token is expired / revoked
    if exc_module.startswith("google.auth") and "RefreshError" in exc_type:
        raise HTTPException(
            status_code=401,
            detail=(
                "Your Google authorisation has been revoked or the refresh "
                "token has expired. Please reconnect your account via "
                "GET /auth/login."
            ),
        )

    # google.auth.exceptions.TransportError  →  network issue
    if exc_module.startswith("google.auth") and "TransportError" in exc_type:
        raise HTTPException(
            status_code=503,
            detail="Could not reach Google's servers. Please try again later.",
        )

    # ------------------------------------------------------------------ #
    # googleapiclient HttpError  →  4xx / 5xx from a Google API endpoint  #
    # ------------------------------------------------------------------ #
    if isinstance(exc, HttpError):
        status = exc.resp.status  # int

        if status == 400:
            raise HTTPException(
                status_code=400,
                detail=f"Google API bad request: {exc.reason}",
            )

        if status == 401:
            raise HTTPException(
                status_code=401,
                detail=(
                    "Google API returned 401 Unauthorized. Your access token "
                    "may be invalid. Please reconnect your account."
                ),
            )

        if status == 403:
            raise HTTPException(
                status_code=403,
                detail=(
                    f"Permission denied by Google API: {exc.reason}. "
                    "Make sure the required OAuth scopes were granted."
                ),
            )

        if status == 404:
            raise HTTPException(
                status_code=404,
                detail=f"Google resource not found: {exc.reason}",
            )

        if status == 429:
            raise HTTPException(
                status_code=429,
                detail="Google API rate limit exceeded. Please try again later.",
            )

        # Generic Google API error
        raise HTTPException(
            status_code=502,
            detail=f"Google API error {status}: {exc.reason}",
        )

    # ------------------------------------------------------------------ #
    # HTTPException already raised by token_manager → pass through        #
    # ------------------------------------------------------------------ #
    if isinstance(exc, HTTPException):
        raise exc

    # ------------------------------------------------------------------ #
    # Unexpected / unknown error                                           #
    # ------------------------------------------------------------------ #
    raise HTTPException(
        status_code=500,
        detail=f"An unexpected error occurred: {exc}",
    )
