"""
Google Drive API routes.

Prefix  : /drive
Tags    : Google Drive

Endpoints
---------
GET   /drive/files       – list files in the connected account
POST  /drive/upload      – upload a file by local path
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user_email
from app.services.drive_service import (
    list_files,
    upload_file,
)

router = APIRouter(
    prefix="/drive",
    tags=["Google Drive"],
)


@router.get("/files")
def drive_files(
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """List the 20 most-recently modified files in the connected Google Drive."""
    return list_files(db, user_email)


@router.post("/upload")
def upload(
    file_path: str,
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """Upload a local file to the connected Google Drive account."""
    return upload_file(db, user_email, file_path)