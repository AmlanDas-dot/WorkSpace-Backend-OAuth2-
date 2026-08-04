"""
Google Docs API routes.

Prefix  : /docs
Tags    : Google Docs

Endpoints
---------
POST   /docs/create                  – create a new document
PUT    /docs/update/{document_id}    – apply batchUpdate requests

The authenticated user's Google email is resolved automatically via
``get_current_user_email`` — callers never supply it directly.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user_email
from app.schemas.docs import (
    DocCreateRequest,
    DocCreateResponse,
    DocUpdateRequest,
    DocUpdateResponse,
)
from app.services.docs_service import (
    create_document,
    update_document,
)

router = APIRouter(prefix="/docs", tags=["Google Docs"])


# --------------------------------------------------------------------------- #
# POST /docs/create                                                            #
# --------------------------------------------------------------------------- #

@router.post("/create", response_model=DocCreateResponse, status_code=201)
def docs_create(
    body: DocCreateRequest,
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Create a new, empty Google Doc.

    **Request body**
    ```json
    { "title": "My Document" }
    ```
    """
    result = create_document(db, user_email, body.title)
    return DocCreateResponse(
        document_id=result["documentId"],
        title=result["title"],
        revision_id=result.get("revisionId", ""),
    )


# --------------------------------------------------------------------------- #
# PUT /docs/update/{document_id}                                               #
# --------------------------------------------------------------------------- #

@router.put("/update/{document_id}", response_model=DocUpdateResponse)
def docs_update(
    document_id: str,
    body: DocUpdateRequest,
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Apply one or more Docs API batchUpdate requests to an existing document.

    **Request body**
    ```json
    {
      "requests": [
        {
          "insertText": {
            "location": {"index": 1},
            "text": "Hello, world!"
          }
        }
      ]
    }
    ```

    See the [Docs API reference](https://developers.google.com/docs/api/reference/rest/v1/documents/batchUpdate)
    for all supported request types.
    """
    result = update_document(db, user_email, document_id, body.requests)
    return DocUpdateResponse(
        document_id=result.get("documentId", document_id),
        replies=result.get("replies", []),
    )
