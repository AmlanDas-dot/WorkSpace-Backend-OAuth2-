"""
Google Sheets API routes.

Prefix  : /sheets
Tags    : Google Sheets

Endpoints
---------
POST   /sheets/create                   – create a new spreadsheet
GET    /sheets/read/{spreadsheet_id}    – read cell values
PUT    /sheets/update/{spreadsheet_id}  – write cell values

The authenticated user's Google email is resolved automatically via
``get_current_user_email`` — callers never supply it directly.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user_email
from app.schemas.sheets import (
    SheetCreateRequest,
    SheetCreateResponse,
    SheetReadResponse,
    SheetUpdateRequest,
    SheetUpdateResponse,
)
from app.services.sheets_service import (
    create_spreadsheet,
    read_spreadsheet,
    update_spreadsheet,
)

router = APIRouter(prefix="/sheets", tags=["Google Sheets"])


# --------------------------------------------------------------------------- #
# POST /sheets/create                                                          #
# --------------------------------------------------------------------------- #

@router.post("/create", response_model=SheetCreateResponse, status_code=201)
def sheets_create(
    body: SheetCreateRequest,
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Create a new Google Spreadsheet.

    **Request body**
    ```json
    { "title": "My Spreadsheet" }
    ```
    """
    result = create_spreadsheet(db, user_email, body.title)
    return SheetCreateResponse(
        spreadsheet_id=result["spreadsheetId"],
        spreadsheet_url=result["spreadsheetUrl"],
        title=result["properties"]["title"],
    )


# --------------------------------------------------------------------------- #
# GET /sheets/read/{spreadsheet_id}                                            #
# --------------------------------------------------------------------------- #

@router.get("/read/{spreadsheet_id}", response_model=SheetReadResponse)
def sheets_read(
    spreadsheet_id: str,
    range_: str = Query(
        "Sheet1",
        alias="range",
        description="A1 notation range, e.g. 'Sheet1!A1:D10' or 'Sheet1'.",
    ),
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Read cell values from a Google Spreadsheet.

    **Query parameters**
    - `range` – A1 notation range (default: `Sheet1`).
    """
    result = read_spreadsheet(db, user_email, spreadsheet_id, range_)
    return SheetReadResponse(
        spreadsheet_id=spreadsheet_id,
        range=result.get("range", range_),
        values=result.get("values", []),
    )


# --------------------------------------------------------------------------- #
# PUT /sheets/update/{spreadsheet_id}                                          #
# --------------------------------------------------------------------------- #

@router.put("/update/{spreadsheet_id}", response_model=SheetUpdateResponse)
def sheets_update(
    spreadsheet_id: str,
    body: SheetUpdateRequest,
    db: Session = Depends(get_db),
    user_email: str = Depends(get_current_user_email),
):
    """
    Write cell values into a Google Spreadsheet.

    **Request body**
    ```json
    {
      "range_": "Sheet1!A1:C2",
      "values": [["Name", "Score", "Grade"], ["Alice", 95, "A"]],
      "value_input_option": "USER_ENTERED"
    }
    ```
    """
    range_value = body.range  # populated via alias "range_"
    result = update_spreadsheet(
        db,
        user_email,
        spreadsheet_id,
        range_value,
        body.values,
        body.value_input_option,
    )
    return SheetUpdateResponse(
        spreadsheet_id=result.get("spreadsheetId", spreadsheet_id),
        updated_range=result.get("updatedRange", range_value),
        updated_rows=result.get("updatedRows", 0),
        updated_columns=result.get("updatedColumns", 0),
        updated_cells=result.get("updatedCells", 0),
    )
