---
name: gsuite-client
description: Used when interacting with Google Suite (Drive, Docs, Sheets, etc.).
---

# Google Suite Client

Interact with Google Suite (Drive file CRUD, upload, download, share, folders) using the `gsuite_client` module in this skill folder.

## To unblock yourself
- Make sure credentials are configured. Either `credentials.json` (OAuth2) or `GOOGLE_SERVICE_ACCOUNT_KEY` env var (service account) must be present.
- If using OAuth2 and `token.json` is stale or missing, the browser consent flow will run automatically.
- The Google Drive API must be enabled in the GCP project.
- The client will need a GCP project to work. For first time setup, can refer to bootstrap.md.

## Official documentation
- [Google Drive API v3 reference](https://developers.google.com/drive/api/reference/rest/v3)
- [google-api-python-client docs](https://googleapis.github.io/google-api-python-client/docs/)
- [Drive search query syntax](https://developers.google.com/drive/api/guides/search-files)
- [OAuth2 scopes for Drive](https://developers.google.com/drive/api/guides/api-specific-auth)
- [google-api-python-client source](https://github.com/googleapis/google-api-python-client)
