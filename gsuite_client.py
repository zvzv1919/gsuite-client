"""
Google Drive CRUD using the official google-api-python-client.

Requires a credentials.json (OAuth2 client secrets) in the working directory,
or a GOOGLE_SERVICE_ACCOUNT_KEY env var pointing to a service-account JSON file.
"""
import io
import os
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload, MediaIoBaseUpload

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/drive"]

def get_creds(scopes=None, credentials_path="credentials.json", token_path="token.json"):
    """Return authorized credentials, refreshing or running OAuth flow as needed.

    If GOOGLE_SERVICE_ACCOUNT_KEY env var is set, uses service-account auth instead.
    """
    scopes = scopes or SCOPES
    sa_key = os.environ.get("GOOGLE_SERVICE_ACCOUNT_KEY")
    if sa_key:
        return service_account.Credentials.from_service_account_file(sa_key, scopes=scopes)
    creds = None
    if Path(token_path).exists():
        creds = Credentials.from_authorized_user_file(token_path, scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
            creds = flow.run_local_server(port=0)
        Path(token_path).write_text(creds.to_json())
    return creds

def drive_service(creds=None):
    """Build and return a Google Drive API v3 service object."""
    creds = creds or get_creds()
    return build("drive", "v3", credentials=creds)

# ── List / Search ──────────────────────────────────────────────────────────

def list_files(service, query=None, page_size=20, order_by="modifiedTime desc",
               fields="files(id, name, mimeType, modifiedTime, size)"):
    """List files, optionally filtered by a Drive query string."""
    params = {"pageSize": page_size, "fields": f"nextPageToken, {fields}"}
    if query:
        params["q"] = query
    if order_by:
        params["orderBy"] = order_by
    return service.files().list(**params).execute().get("files", [])

def get_file(service, file_id, fields="id, name, mimeType, modifiedTime, size, parents, webViewLink"):
    """Get metadata for a single file."""
    return service.files().get(fileId=file_id, fields=fields).execute()

# ── Create ─────────────────────────────────────────────────────────────────

def create_folder(service, name, parent_id=None):
    """Create a folder and return its metadata."""
    meta = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        meta["parents"] = [parent_id]
    return service.files().create(body=meta, fields="id, name, webViewLink").execute()

def upload_file(service, local_path, name=None, mime_type=None, parent_id=None):
    """Upload a local file to Drive and return its metadata."""
    local_path = Path(local_path)
    meta = {"name": name or local_path.name}
    if parent_id:
        meta["parents"] = [parent_id]
    media = MediaFileUpload(str(local_path), mimetype=mime_type, resumable=True)
    return service.files().create(body=meta, media_body=media, fields="id, name, webViewLink").execute()

def create_file(service, name, content, mime_type="text/plain", parent_id=None):
    """Create a file from in-memory content (str or bytes)."""
    meta = {"name": name}
    if parent_id:
        meta["parents"] = [parent_id]
    if isinstance(content, str):
        content = content.encode()
    media = MediaIoBaseUpload(io.BytesIO(content), mimetype=mime_type, resumable=True)
    return service.files().create(body=meta, media_body=media, fields="id, name, webViewLink").execute()

# ── Read / Download ────────────────────────────────────────────────────────

def download_file(service, file_id, dest_path):
    """Download a Drive file to a local path."""
    request = service.files().get_media(fileId=file_id)
    dest_path = Path(dest_path)
    with open(dest_path, "wb") as f:
        downloader = MediaIoBaseDownload(f, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dest_path

def read_file(service, file_id):
    """Download a Drive file's content into memory and return bytes."""
    request = service.files().get_media(fileId=file_id)
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()

def export_google_doc(service, file_id, mime_type="text/plain"):
    """Export a Google Workspace document (Docs/Sheets/Slides) to the given MIME type."""
    return service.files().export(fileId=file_id, mimeType=mime_type).execute()

# ── Update ─────────────────────────────────────────────────────────────────

def update_file(service, file_id, content=None, name=None, mime_type=None):
    """Update a file's content and/or metadata."""
    meta = {}
    if name:
        meta["name"] = name
    kwargs = {"fileId": file_id, "fields": "id, name, modifiedTime"}
    if meta:
        kwargs["body"] = meta
    if content is not None:
        if isinstance(content, str):
            content = content.encode()
        kwargs["media_body"] = MediaIoBaseUpload(
            io.BytesIO(content), mimetype=mime_type or "text/plain", resumable=True,
        )
    return service.files().update(**kwargs).execute()

def move_file(service, file_id, new_parent_id):
    """Move a file to a different folder."""
    current = service.files().get(fileId=file_id, fields="parents").execute()
    old_parents = ",".join(current.get("parents", []))
    return service.files().update(
        fileId=file_id, addParents=new_parent_id, removeParents=old_parents, fields="id, parents",
    ).execute()

# ── Delete ─────────────────────────────────────────────────────────────────

def delete_file(service, file_id):
    """Permanently delete a file (bypasses trash)."""
    service.files().delete(fileId=file_id).execute()

def trash_file(service, file_id):
    """Move a file to trash (recoverable)."""
    return service.files().update(fileId=file_id, body={"trashed": True}).execute()

# ── Permissions / Sharing ──────────────────────────────────────────────────

def share_file(service, file_id, email, role="reader", notify=True):
    """Share a file with a user by email. Role: owner | organizer | writer | commenter | reader."""
    perm = {"type": "user", "role": role, "emailAddress": email}
    return service.permissions().create(
        fileId=file_id, body=perm, sendNotificationEmail=notify, fields="id, role, emailAddress",
    ).execute()

def list_permissions(service, file_id):
    """List all permissions on a file."""
    return service.permissions().list(
        fileId=file_id, fields="permissions(id, role, type, emailAddress)",
    ).execute().get("permissions", [])

if __name__ == "__main__":
    svc = drive_service()

    # ── List recent files ──────────────────────────────────────────────────
    print("=== Recent files ===")
    for f in list_files(svc, page_size=10):
        print(f"  {f['name']:40s}  {f['id']}  {f.get('mimeType', '')}")

    # ── Create a text file ─────────────────────────────────────────────────
    # created = create_file(svc, "hello.txt", "Hello from gsuite-client!\n")
    # print(f"\nCreated: {created['name']}  id={created['id']}  {created.get('webViewLink', '')}")

    # ── Read it back ───────────────────────────────────────────────────────
    # content = read_file(svc, created["id"])
    # print(f"Content: {content.decode()}")

    # ── Update it ──────────────────────────────────────────────────────────
    # updated = update_file(svc, created["id"], content="Updated content.\n", name="hello_updated.txt")
    # print(f"Updated: {updated['name']}  modified={updated['modifiedTime']}")

    # ── Folder + move ──────────────────────────────────────────────────────
    # folder = create_folder(svc, "test-folder")
    # print(f"\nFolder: {folder['name']}  id={folder['id']}")
    # move_file(svc, created["id"], folder["id"])
    # print(f"Moved {created['name']} into {folder['name']}")

    # ── Share ──────────────────────────────────────────────────────────────
    # share_file(svc, created["id"], "collaborator@example.com", role="writer")

    # ── Trash / delete ─────────────────────────────────────────────────────
    # trash_file(svc, created["id"])
    # delete_file(svc, created["id"])
    # delete_file(svc, folder["id"])
