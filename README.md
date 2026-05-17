# gsuite-client

Google Suite CRUD client using the official [`google-api-python-client`](https://github.com/googleapis/google-api-python-client).  
Currently covers **Google Drive** — file listing, upload, download, update, delete, sharing.

## Setup

```bash
uv sync
```

### Credentials

You need **one** of the following:

#### Option A — OAuth2 (interactive, for personal / user-delegated access)

1. Go to the [Google Cloud Console → APIs & Services → Credentials](https://console.cloud.google.com/apis/credentials).
2. Create an **OAuth 2.0 Client ID** (Desktop app).
3. Download the JSON and save it as `credentials.json` in this directory.
4. On first run the browser will open for consent; a `token.json` is cached afterwards.

#### Option B — Service Account (headless / server)

1. Create a service account in the Cloud Console and download the key JSON.
2. Set the env var:

```bash
echo 'GOOGLE_SERVICE_ACCOUNT_KEY=/path/to/service-account.json' > .env
```

> **Note:** Enable the **Google Drive API** in your GCP project regardless of auth method.

### Required OAuth scopes

| Scope | Purpose |
|---|---|
| `https://www.googleapis.com/auth/drive` | Full Drive access (read, write, delete, share) |

Use `https://www.googleapis.com/auth/drive.readonly` if you only need read access.

## Usage

```bash
uv run python gsuite_client.py
```

### As a library

```python
from gsuite_client import drive_service, list_files, create_file, download_file

svc = drive_service()

# List files
for f in list_files(svc, page_size=5):
    print(f["name"], f["id"])

# Create a text file
created = create_file(svc, "notes.txt", "Hello world\n")

# Download
download_file(svc, created["id"], "notes_local.txt")
```

## API Reference

| Function | Description |
|---|---|
| `get_creds(scopes, credentials_path, token_path)` | Authenticate via OAuth2 or service account |
| `drive_service(creds)` | Build a Drive API v3 service object |
| `list_files(service, query, page_size, fields)` | List / search files |
| `get_file(service, file_id, fields)` | Get single file metadata |
| `create_folder(service, name, parent_id)` | Create a folder |
| `upload_file(service, local_path, name, mime_type, parent_id)` | Upload a local file |
| `create_file(service, name, content, mime_type, parent_id)` | Create file from in-memory content |
| `download_file(service, file_id, dest_path)` | Download to local path |
| `read_file(service, file_id)` | Download content into memory |
| `export_google_doc(service, file_id, mime_type)` | Export Google Docs/Sheets/Slides |
| `update_file(service, file_id, content, name, mime_type)` | Update content and/or metadata |
| `move_file(service, file_id, new_parent_id)` | Move to a different folder |
| `delete_file(service, file_id)` | Permanently delete |
| `trash_file(service, file_id)` | Move to trash |
| `share_file(service, file_id, email, role, notify)` | Share with a user |
| `list_permissions(service, file_id)` | List sharing permissions |

## Drive query syntax

The `query` parameter in `list_files` uses [Drive search query syntax](https://developers.google.com/drive/api/guides/search-files):

```python
list_files(svc, query="name contains 'report' and mimeType='application/pdf'")
list_files(svc, query="'<folder_id>' in parents and trashed=false")
```
