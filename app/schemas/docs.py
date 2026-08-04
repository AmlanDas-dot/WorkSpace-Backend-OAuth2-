"""Request / response schemas for the Google Docs endpoints."""

from typing import Any, Dict, List
from pydantic import BaseModel, Field


# ------------------------------------------------------------------ #
# POST /docs/create                                                   #
# ------------------------------------------------------------------ #

class DocCreateRequest(BaseModel):
    title: str = Field(..., description="Title for the new document.")


class DocCreateResponse(BaseModel):
    document_id: str
    title: str
    revision_id: str


# ------------------------------------------------------------------ #
# PUT /docs/update/{document_id}                                      #
# ------------------------------------------------------------------ #

class DocUpdateRequest(BaseModel):
    requests: List[Dict[str, Any]] = Field(
        ...,
        description=(
            "List of Docs API Request objects in batchUpdate format. "
            "See https://developers.google.com/docs/api/reference/rest/v1/documents/batchUpdate"
        ),
    )


class DocUpdateResponse(BaseModel):
    document_id: str
    replies: List[Dict[str, Any]]
