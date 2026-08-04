import os

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.api.auth import router as auth_router
from app.api.docs import router as docs_router
from app.api.drive import router as drive_router
from app.api.sheets import router as sheets_router
from app.core.config import settings
from app.database import Base, engine

import app.models  # noqa: F401  – ensures all ORM models are registered

# Create the FastAPI application (only once — a second instantiation would
# discard the middleware registered below).
app = FastAPI(
    title="Google Workspace Integration API",
    version="1.0.0",
    description=(
        "OAuth 2.0 + PKCE authenticated integration with Google Drive, "
        "Google Sheets, and Google Docs."
    ),
)

# SessionMiddleware signs the browser cookie with SECRET_KEY so the
# code_verifier and OAuth state stored in /auth/login survive until
# /auth/callback.  Must be added BEFORE any route handler runs.
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
)

# Create database tables (idempotent — safe to call on every startup).
Base.metadata.create_all(bind=engine)

# Register routers
app.include_router(auth_router)
app.include_router(drive_router)
app.include_router(sheets_router)
app.include_router(docs_router)


@app.get("/")
def root():
    return {
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "auth": [
                "GET  /auth/status",
                "GET  /auth/login",
                "GET  /auth/callback",
                "DELETE /auth/disconnect",
            ],
            "drive": [
                "GET  /drive/files",
                "POST /drive/upload",
            ],
            "sheets": [
                "POST /sheets/create",
                "GET  /sheets/read/{spreadsheet_id}",
                "PUT  /sheets/update/{spreadsheet_id}",
            ],
            "docs": [
                "POST /docs/create",
                "PUT  /docs/update/{document_id}",
            ],
        },
    }