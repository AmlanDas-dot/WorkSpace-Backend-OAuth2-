from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.google_token import GoogleToken


def get_current_user_email(
    db: Session = Depends(get_db)
):
    token = db.query(GoogleToken).first()

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Google account not connected."
        )

    return token.google_email