"""
Google Docs service layer.

Follows the same pattern as drive_service.py and sheets_service.py.
All Google API errors bubble up as FastAPI HTTPExceptions via
handle_google_api_error().
"""

from googleapiclient.discovery import build
from sqlalchemy.orm import Session

from app.services.token_manager import get_google_credentials
from app.core.exceptions import handle_google_api_error


# --------------------------------------------------------------------------- #
# Internal helper                                                              #
# --------------------------------------------------------------------------- #

def _get_docs_service(db: Session, user_email: str):
    """Build and return an authenticated Docs v1 API client."""
    creds = get_google_credentials(db, user_email)
    return build("docs", "v1", credentials=creds)


# --------------------------------------------------------------------------- #
# Public service functions                                                     #
# --------------------------------------------------------------------------- #

def create_document(db: Session, user_email: str, title: str) -> dict:
    """
    Create a new, empty Google Doc with the given *title*.

    Returns the document resource (includes documentId, title, revisionId,
    etc.).
    """
    service = _get_docs_service(db, user_email)
    try:
        document = (
            service.documents()
            .create(body={"title": title})
            .execute()
        )
        return document
    except Exception as exc:
        handle_google_api_error(exc)


def update_document(
    db: Session,
    user_email: str,
    document_id: str,
    requests: list[dict],
) -> dict:
    """
    Apply a list of *requests* (Docs API batchUpdate format) to the document
    identified by *document_id*.

    Each item in *requests* is a dict matching the Docs API ``Request``
    schema, for example::

        {
            "insertText": {
                "location": {"index": 1},
                "text": "Hello, world!"
            }
        }

    Returns the batchUpdate response resource.

    Reference:
        https://developers.google.com/docs/api/reference/rest/v1/documents/batchUpdate
    """
    service = _get_docs_service(db, user_email)
    body = {"requests": requests}
    try:
        result = (
            service.documents()
            .batchUpdate(documentId=document_id, body=body)
            .execute()
        )
        return result
    except Exception as exc:
        handle_google_api_error(exc)
