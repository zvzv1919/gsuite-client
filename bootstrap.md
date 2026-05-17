# Bootstrap

End-to-end setup to go from zero to a working Drive client authenticated as your personal Google account.

## 1. Create a GCP project

1. Go to https://console.cloud.google.com/projectcreate
2. Name it anything (e.g. `gsuite-client`) and create.
3. Make sure the new project is selected in the top bar for every step below.

## 2. Enable the Google Drive API

1. Go to https://console.cloud.google.com/apis/library/drive.googleapis.com
2. Click **Enable**. (Propagation takes ~30s.)

## 3. Configure the OAuth consent screen

1. Go to https://console.cloud.google.com/apis/credentials/consent
2. User type: **External** → Create.
3. Fill in app name, support email, developer contact. Skip scopes/optional fields.
4. Under **Test users**, add your personal Gmail (e.g. `you@gmail.com`).
   - Required while the app is in **Testing** mode — non-test users will see a "has not completed verification" error.

## 4. Create OAuth 2.0 desktop client credentials

1. Go to https://console.cloud.google.com/apis/credentials
2. **Create Credentials** → **OAuth client ID** → Application type: **Desktop app**.
3. Download the JSON and save as `credentials.json` in this repo's root.

## 5. Install dependencies

```bash
uv sync
```

## 6. First run — browser consent

```bash
uv run python gsuite_client.py
```

- A browser window opens. Sign in with the **same Gmail you added as a test user**.
- Click through the "Google hasn't verified this app" warning (Advanced → Go to ...).
- Approve the Drive scope.
- A `token.json` is written next to `credentials.json`. Future runs reuse it silently and refresh as needed.

## 7. Verify

```python
from gsuite_client import drive_service, list_files
svc = drive_service()
print(svc.about().get(fields='user').execute()['user']['emailAddress'])
for f in list_files(svc, page_size=5):
    print(f['name'], f['id'])
```

You should see your Gmail address and 5 recent files.

## Troubleshooting

| Error | Fix |
|---|---|
| `has not completed the Google verification process` | Add your Gmail under **Test users** (step 3). |
| `Google Drive API has not been used in project ... or it is disabled` | Enable the Drive API (step 2), wait 30s, retry. |
| `FileNotFoundError: credentials.json` | You skipped step 4 — download the OAuth client JSON. |
| Token expired / scopes changed | Delete `token.json` and re-run to re-consent. |

## Switching accounts

Delete `token.json` and re-run — the browser flow will let you pick a different Google account. (The new account must also be a test user on the same OAuth consent screen.)
