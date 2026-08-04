"""
Google Sheets service layer.

Mirrors the pattern of drive_service.py — a thin helper that builds an
authenticated Sheets API client, then exposes one function per operation.

All Google API errors are translated to FastAPI HTTPExceptions by
handle_google_api_error() so callers get clean, meaningful responses.
"""

from googleapiclient.discovery import build
from sqlalchemy.orm import Session

from app.services.token_manager import get_google_credentials
from app.core.exceptions import handle_google_api_error


# --------------------------------------------------------------------------- #
# Internal helper                                                              #
# --------------------------------------------------------------------------- #

def _get_sheets_service(db: Session, user_email: str):
    """Build and return an authenticated Sheets v4 API client."""
    creds = get_google_credentials(db, user_email)
    return build("sheets", "v4", credentials=creds)


# --------------------------------------------------------------------------- #
# Public service functions                                                     #
# --------------------------------------------------------------------------- #

def create_spreadsheet(db: Session, user_email: str, title: str) -> dict:
    """
    Create a new, empty Google Spreadsheet with the given *title*.

    Returns the full spreadsheet resource returned by the API
    (includes spreadsheetId, spreadsheetUrl, etc.).
    """
    service = _get_sheets_service(db, user_email)
    try:
        spreadsheet = (
            service.spreadsheets()
            .create(
                body={"properties": {"title": title}},
                fields="spreadsheetId,spreadsheetUrl,properties/title",
            )
            .execute()
        )
        return spreadsheet
    except Exception as exc:
        handle_google_api_error(exc)


def read_spreadsheet(
    db: Session,
    user_email: str,
    spreadsheet_id: str,
    range_: str = "Sheet1",
) -> dict:
    """
    Read cell values from *range_* in the spreadsheet identified by
    *spreadsheet_id*.

    *range_* follows the A1 notation used by the Sheets API, e.g.
    ``"Sheet1!A1:D10"`` or just ``"Sheet1"`` to read the whole sheet.

    Returns a dict with keys ``range``, ``majorDimension``, ``values``
    (the raw response from spreadsheets.values.get).
    """
    service = _get_sheets_service(db, user_email)
    try:
        result = (
            service.spreadsheets()
            .values()
            .get(
                spreadsheetId=spreadsheet_id,
                range=range_,
            )
            .execute()
        )
        return result
    except Exception as exc:
        handle_google_api_error(exc)


def update_spreadsheet(
    db: Session,
    user_email: str,
    spreadsheet_id: str,
    range_: str,
    values: list[list],
    value_input_option: str = "USER_ENTERED",
) -> dict:
    """
    Write *values* into *range_* of the given spreadsheet.

    *values* must be a 2-D list: ``[["A1", "B1"], ["A2", "B2"], ...]``.

    *value_input_option* controls how Google interprets the input:
        - ``"RAW"``          – values are stored as-is.
        - ``"USER_ENTERED"`` – Google parses numbers, dates, formulas, etc.

    Returns the update response resource.
    """
    service = _get_sheets_service(db, user_email)
    body = {
        "range": range_,
        "majorDimension": "ROWS",
        "values": values,
    }
    try:
        result = (
            service.spreadsheets()
            .values()
            .update(
                spreadsheetId=spreadsheet_id,
                range=range_,
                valueInputOption=value_input_option,
                body=body,
            )
            .execute()
        )
        return result
    except Exception as exc:
        handle_google_api_error(exc)
