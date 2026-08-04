from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class GoogleToken(Base):
    __tablename__ = "google_tokens"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    google_email = Column(String)

    access_token = Column(String)

    refresh_token = Column(String)

    token_expiry = Column(DateTime)

    scopes = Column(String)

    user = relationship(
        "User",
        back_populates="google_connection"
    )