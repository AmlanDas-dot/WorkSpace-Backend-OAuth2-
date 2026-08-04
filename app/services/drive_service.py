from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from app.services.token_manager import get_google_credentials


def get_drive_service(db, user_email):
    creds = get_google_credentials(db, user_email)
    return build("drive", "v3", credentials=creds)


def list_files(db, user_email):
    service = get_drive_service(db, user_email)

    results = (
        service.files()
        .list(
            pageSize=20,
            fields="files(id,name,mimeType,modifiedTime)"
        )
        .execute()
    )

    return results.get("files", [])


def upload_file(db, user_email, file_path):
    service = get_drive_service(db, user_email)

    media = MediaFileUpload(file_path, resumable=True)

    from pathlib import Path

    file_metadata = {
        "name": Path(file_path).name
    }

    uploaded = (
        service.files()
        .create(
            body=file_metadata,
            media_body=media,
            fields="id,name"
        )
        .execute()
    )

    return uploaded