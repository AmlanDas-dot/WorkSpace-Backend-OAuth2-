"""Request / response schemas for the Google Sheets endpoints."""

from typing import Any, List, Optional
from pydantic import BaseModel, Field


# ------------------------------------------------------------------ #
# POST /sheets/create                                                 #
# ------------------------------------------------------------------ #

class SheetCreateRequest(BaseModel):
    title: str = Field(..., description="Title for the new spreadsheet.")


class SheetCreateResponse(BaseModel):
    spreadsheet_id: str
    spreadsheet_url: str
    title: str


# ------------------------------------------------------------------ #
# GET /sheets/read/{spreadsheet_id}                                   #
# ------------------------------------------------------------------ #

class SheetReadResponse(BaseModel):
    spreadsheet_id: str
    range: str
    values: List[List[Any]]


# ------------------------------------------------------------------ #
# PUT /sheets/update/{spreadsheet_id}                                 #
# ------------------------------------------------------------------ #

class SheetUpdateRequest(BaseModel):
    range: str = Field(
        ...,
        description="A1 notation range, e.g. 'Sheet1!A1:C3'.",
        alias="range_",
    )
    values: List[List[Any]] = Field(
        ...,
        description="2-D array of cell values to write.",
    )
    value_input_option: Optional[str] = Field(
        "USER_ENTERED",
        description="'USER_ENTERED' (default) or 'RAW'.",
    )

    model_config = {"populate_by_name": True}


class SheetUpdateResponse(BaseModel):
    spreadsheet_id: str
    updated_range: str
    updated_rows: int
    updated_columns: int
    updated_cells: int
