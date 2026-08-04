# API Documentation

## Google Workspace Integration Using OAuth 2.0

**Version:** 1.0.0
**Framework:** FastAPI (Python)
**Database:** SQLite with SQLAlchemy ORM
**Authentication:** Google OAuth 2.0 with PKCE

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Base URL](#2-base-url)
3. [Authentication Flow](#3-authentication-flow)
4. [API Endpoint Summary](#4-api-endpoint-summary)
5. [Detailed Endpoint Documentation](#5-detailed-endpoint-documentation)
   - [Authentication](#51-authentication)
   - [Google Drive](#52-google-drive)
   - [Google Sheets](#53-google-sheets)
   - [Google Docs](#54-google-docs)
6. [Request and Response Models](#6-request-and-response-models)
7. [Authentication and Authorization](#7-authentication-and-authorization)
8. [Error Handling](#8-error-handling)
9. [Database Overview](#9-database-overview)
10. [Token Lifecycle](#10-token-lifecycle)
11. [Complete API Workflow](#11-complete-api-workflow)
12. [Security Considerations](#12-security-considerations)
13. [Testing](#13-testing)
14. [Conclusion](#14-conclusion)

---

## 1. Project Overview

This API provides a backend integration with Google Workspace services. It allows users to connect their Google account via OAuth 2.0 and perform operations on Google Drive, Google Sheets, and Google Docs through a set of RESTful endpoints.

The application handles the complete OAuth lifecycle including login, token storage, automatic token refresh, and account disconnection with token revocation.

---

## 2. Base URL

```
http://localhost:8000
```

All endpoints documented below are relative to this base URL.

---

## 3. Authentication Flow

The API uses the OAuth 2.0 Authorization Code flow with Proof Key for Code Exchange (PKCE).

```
1. Client calls GET /auth/login
2. Server redirects to Google OAuth consent screen
3. User grants permission on Google's page
4. Google redirects to GET /auth/callback with an authorization code
5. Server exchanges the code for access and refresh tokens
6. Tokens are stored in the SQLite database
7. All subsequent API calls use the stored tokens automatically
8. Expired access tokens are refreshed transparently using the refresh token
```

No manual token management is required by the API consumer after the initial login.

---

## 4. API Endpoint Summary

| Method   | Endpoint                              | Description                          |
|----------|---------------------------------------|--------------------------------------|
| GET      | /auth/login                           | Redirect to Google OAuth             |
| GET      | /auth/callback                        | Handle OAuth callback                |
| GET      | /auth/status                          | Check connection status              |
| DELETE   | /auth/disconnect                      | Revoke access and delete tokens      |
| GET      | /drive/files                          | List Google Drive files              |
| POST     | /drive/upload                         | Upload a file to Google Drive        |
| POST     | /sheets/create                        | Create a new spreadsheet             |
| GET      | /sheets/read/{spreadsheet_id}         | Read data from a spreadsheet         |
| PUT      | /sheets/update/{spreadsheet_id}       | Write data to a spreadsheet          |
| POST     | /docs/create                          | Create a new document                |
| PUT      | /docs/update/{document_id}            | Update an existing document          |

---

## 5. Detailed Endpoint Documentation

### 5.1 Authentication

---

#### GET /auth/login

Initiates the Google OAuth 2.0 login flow. Redirects the user to Google's consent screen.

**Request Parameters:** None

**Success Response:**

| Status | Description                                                |
|--------|------------------------------------------------------------|
| 307    | Temporary Redirect to Google's OAuth authorization URL     |

**Error Responses:**

| Status | Description                          |
|--------|--------------------------------------|
| 500    | Server configuration error           |

**Example Request:**

```
GET /auth/login
```

**Example Response:**

The browser is redirected to:

```
https://accounts.google.com/o/oauth2/auth?client_id=...&redirect_uri=...&scope=...&state=...&code_challenge=...&code_challenge_method=S256
```

---

#### GET /auth/callback

Handles the redirect from Google after the user grants or denies permission. Exchanges the authorization code for access and refresh tokens, creates the user record if it does not exist, and stores the tokens in the database.

**Request Parameters:**

| Parameter | Location | Type   | Required | Description                        |
|-----------|----------|--------|----------|------------------------------------|
| code      | Query    | string | Yes      | Authorization code from Google     |
| state     | Query    | string | Yes      | Anti-CSRF state parameter          |
| scope     | Query    | string | Yes      | Granted scopes                     |

These parameters are provided automatically by Google's redirect. This endpoint is not called manually.

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Account connected successfully       |

```json
{
  "message": "Google account connected successfully",
  "email": "user@example.com"
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 400    | OAuth session expired or missing               |

```json
{
  "detail": "OAuth session expired or missing. Please restart the login flow."
}
```

---

#### GET /auth/status

Returns the current Google account connection status.

**Request Parameters:** None

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Status returned successfully         |

When connected:

```json
{
  "connected": true,
  "email": "user@example.com",
  "scopes": [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents"
  ]
}
```

When not connected:

```json
{
  "connected": false
}
```

---

#### DELETE /auth/disconnect

Revokes the Google OAuth token at Google's revocation endpoint and deletes the stored credentials from the local database.

**Request Parameters:** None. The connected user is resolved automatically.

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Account disconnected                 |

```json
{
  "message": "Google account disconnected successfully.",
  "email": "user@example.com"
}
```

If the token was already revoked on Google's side:

```json
{
  "message": "Google account disconnected locally. The token may have already been revoked on Google's side.",
  "email": "user@example.com"
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account is connected                 |
| 404    | Token record not found in the database         |

---

### 5.2 Google Drive

---

#### GET /drive/files

Lists the 20 most recently modified files in the connected Google Drive account.

**Request Parameters:** None. The connected user is resolved automatically.

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | File list returned                   |

```json
[
  {
    "id": "1aBcDeFgHiJkLmNoPqRsTuVwXyZ",
    "name": "Project Report.docx",
    "mimeType": "application/vnd.google-apps.document",
    "modifiedTime": "2026-07-15T10:30:00.000Z"
  },
  {
    "id": "2zYxWvUtSrQpOnMlKjIhGfEdCbA",
    "name": "Budget.xlsx",
    "mimeType": "application/vnd.google-apps.spreadsheet",
    "modifiedTime": "2026-07-14T15:45:00.000Z"
  }
]
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |

---

#### POST /drive/upload

Uploads a local file to the connected Google Drive account.

**Request Parameters:**

| Parameter | Location | Type   | Required | Description                     |
|-----------|----------|--------|----------|---------------------------------|
| file_path | Query    | string | Yes      | Absolute path to the local file |

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | File uploaded successfully           |

```json
{
  "id": "1aBcDeFgHiJkLmNoPqRsTuVwXyZ",
  "name": "report.pdf"
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |
| 500    | File not found or upload failed                |

**Example Request:**

```
POST /drive/upload?file_path=C%3A%5CUsers%5Cuser%5CDocuments%5Creport.pdf
```

---

### 5.3 Google Sheets

---

#### POST /sheets/create

Creates a new empty Google Spreadsheet with the specified title.

**Request Body:**

| Field | Type   | Required | Description                        |
|-------|--------|----------|------------------------------------|
| title | string | Yes      | Title for the new spreadsheet      |

```json
{
  "title": "Sales Report Q3"
}
```

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 201    | Spreadsheet created                  |

```json
{
  "spreadsheet_id": "1Rj9eS4ykvLn_HUu72TYvjLRExh9act0amlprLIRkOgA",
  "spreadsheet_url": "https://docs.google.com/spreadsheets/d/1Rj9eS4ykvLn_HUu72TYvjLRExh9act0amlprLIRkOgA/edit",
  "title": "Sales Report Q3"
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |
| 422    | Validation error (missing or invalid title)    |

---

#### GET /sheets/read/{spreadsheet_id}

Reads cell values from a specified range in a Google Spreadsheet.

**Path Parameters:**

| Parameter      | Type   | Required | Description              |
|----------------|--------|----------|--------------------------|
| spreadsheet_id | string | Yes      | Google Spreadsheet ID    |

**Query Parameters:**

| Parameter | Type   | Required | Default  | Description                                         |
|-----------|--------|----------|----------|-----------------------------------------------------|
| range     | string | No       | Sheet1   | A1 notation range (e.g., `Sheet1!A1:D10`)           |

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Data read successfully               |

```json
{
  "spreadsheet_id": "1Rj9eS4ykvLn_HUu72TYvjLRExh9act0amlprLIRkOgA",
  "range": "Sheet1!A1:C3",
  "values": [
    ["Name", "Score", "Grade"],
    ["Alice", "95", "A"],
    ["Bob", "87", "B"]
  ]
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |
| 404    | Spreadsheet not found                          |

**Example Request:**

```
GET /sheets/read/1Rj9eS4ykvLn_HUu72TYvjLRExh9act0amlprLIRkOgA?range=Sheet1!A1:C3
```

---

#### PUT /sheets/update/{spreadsheet_id}

Writes cell values to a specified range in a Google Spreadsheet.

**Path Parameters:**

| Parameter      | Type   | Required | Description              |
|----------------|--------|----------|--------------------------|
| spreadsheet_id | string | Yes      | Google Spreadsheet ID    |

**Request Body:**

| Field              | Type             | Required | Default       | Description                               |
|--------------------|------------------|----------|---------------|-------------------------------------------|
| range_             | string           | Yes      | --            | A1 notation range (e.g., `Sheet1!A1:C2`)  |
| values             | array of arrays  | Yes      | --            | 2D array of cell values to write          |
| value_input_option | string           | No       | USER_ENTERED  | `USER_ENTERED` or `RAW`                   |

```json
{
  "range_": "Sheet1!A1:C2",
  "values": [
    ["Name", "Score", "Grade"],
    ["Alice", 95, "A"]
  ],
  "value_input_option": "USER_ENTERED"
}
```

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Data written successfully            |

```json
{
  "spreadsheet_id": "1Rj9eS4ykvLn_HUu72TYvjLRExh9act0amlprLIRkOgA",
  "updated_range": "Sheet1!A1:C2",
  "updated_rows": 2,
  "updated_columns": 3,
  "updated_cells": 6
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |
| 404    | Spreadsheet not found                          |
| 422    | Validation error (missing range or values)     |

---

### 5.4 Google Docs

---

#### POST /docs/create

Creates a new empty Google Document with the specified title.

**Request Body:**

| Field | Type   | Required | Description                      |
|-------|--------|----------|----------------------------------|
| title | string | Yes      | Title for the new document       |

```json
{
  "title": "Meeting Notes - July 2026"
}
```

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 201    | Document created                     |

```json
{
  "document_id": "11iM-Bi8iEdSal60gqwWANDpntmxqTlzZ41JnPeXJMOk",
  "title": "Meeting Notes - July 2026",
  "revision_id": "ALm37BXcR..."
}
```

**Error Responses:**

| Status | Description                                    |
|--------|------------------------------------------------|
| 401    | No Google account connected or token expired   |
| 403    | Insufficient permissions                       |
| 422    | Validation error (missing or invalid title)    |

---

#### PUT /docs/update/{document_id}

Applies one or more batch update operations to an existing Google Document. Uses the Google Docs API batchUpdate format.

**Path Parameters:**

| Parameter   | Type   | Required | Description            |
|-------------|--------|----------|------------------------|
| document_id | string | Yes      | Google Document ID     |

**Request Body:**

| Field    | Type            | Required | Description                                              |
|----------|-----------------|----------|----------------------------------------------------------|
| requests | array of objects | Yes     | List of Docs API Request objects in batchUpdate format   |

```json
{
  "requests": [
    {
      "insertText": {
        "location": { "index": 1 },
        "text": "Hello, world!\n"
      }
    }
  ]
}
```

For a full reference of supported request types, see the [Google Docs API batchUpdate documentation](https://developers.google.com/docs/api/reference/rest/v1/documents/batchUpdate).

**Success Response:**

| Status | Description                          |
|--------|--------------------------------------|
| 200    | Document updated successfully        |

```json
{
  "document_id": "11iM-Bi8iEdSal60gqwWANDpntmxqTlzZ41JnPeXJMOk",
  "replies": [
    {}
  ]
}
```

**Error Responses:**

| Status | Description                                          |
|--------|------------------------------------------------------|
| 400    | Invalid request body or malformed batchUpdate        |
| 401    | No Google account connected or token expired         |
| 403    | Insufficient permissions                             |
| 404    | Document not found                                   |

---

## 6. Request and Response Models

### Authentication Models

**Connection Status Response (Connected)**

| Field     | Type     | Description                    |
|-----------|----------|--------------------------------|
| connected | boolean  | Always `true` when connected   |
| email     | string   | Connected Google email address |
| scopes    | string[] | List of granted OAuth scopes   |

**Connection Status Response (Not Connected)**

| Field     | Type     | Description                       |
|-----------|----------|-----------------------------------|
| connected | boolean  | Always `false` when disconnected  |

**Disconnect Response**

| Field   | Type   | Description                  |
|---------|--------|------------------------------|
| message | string | Status message               |
| email   | string | Disconnected email address   |

### Google Sheets Models

**SheetCreateRequest**

| Field | Type   | Required | Description               |
|-------|--------|----------|---------------------------|
| title | string | Yes      | Title for the spreadsheet |

**SheetCreateResponse**

| Field           | Type   | Description                      |
|-----------------|--------|----------------------------------|
| spreadsheet_id  | string | Unique spreadsheet identifier    |
| spreadsheet_url | string | URL to open in Google Sheets     |
| title           | string | Title of the created spreadsheet |

**SheetReadResponse**

| Field          | Type            | Description                     |
|----------------|-----------------|---------------------------------|
| spreadsheet_id | string          | Spreadsheet identifier          |
| range          | string          | Actual range that was read      |
| values         | array of arrays | 2D array of cell values         |

**SheetUpdateRequest**

| Field              | Type            | Required | Description                        |
|--------------------|-----------------|----------|------------------------------------|
| range_             | string          | Yes      | A1 notation range                  |
| values             | array of arrays | Yes      | 2D array of cell values to write   |
| value_input_option | string          | No       | `USER_ENTERED` (default) or `RAW`  |

**SheetUpdateResponse**

| Field           | Type   | Description                       |
|-----------------|--------|-----------------------------------|
| spreadsheet_id  | string | Spreadsheet identifier            |
| updated_range   | string | Range that was updated            |
| updated_rows    | int    | Number of rows updated            |
| updated_columns | int    | Number of columns updated         |
| updated_cells   | int    | Total number of cells updated     |

### Google Docs Models

**DocCreateRequest**

| Field | Type   | Required | Description             |
|-------|--------|----------|-------------------------|
| title | string | Yes      | Title for the document  |

**DocCreateResponse**

| Field       | Type   | Description                    |
|-------------|--------|--------------------------------|
| document_id | string | Unique document identifier     |
| title       | string | Title of the created document  |
| revision_id | string | Revision identifier            |

**DocUpdateRequest**

| Field    | Type            | Required | Description                         |
|----------|-----------------|----------|-------------------------------------|
| requests | array of objects | Yes     | Docs API batchUpdate request list  |

**DocUpdateResponse**

| Field       | Type            | Description                    |
|-------------|-----------------|--------------------------------|
| document_id | string          | Document identifier            |
| replies     | array of objects | Replies from each request      |

---

## 7. Authentication and Authorization

All API endpoints (except `/auth/login`, `/auth/callback`, and `/auth/status`) require a connected Google account. The system resolves the current user automatically through dependency injection. There is no need to pass tokens or email addresses in requests.

**OAuth Scopes Requested:**

| Scope                                                    | Purpose                          |
|----------------------------------------------------------|----------------------------------|
| `openid`                                                 | OpenID Connect authentication    |
| `https://www.googleapis.com/auth/userinfo.email`         | Read user email address          |
| `https://www.googleapis.com/auth/userinfo.profile`       | Read user profile information    |
| `https://www.googleapis.com/auth/drive.file`             | Access files created by the app  |
| `https://www.googleapis.com/auth/spreadsheets`           | Full access to Google Sheets     |
| `https://www.googleapis.com/auth/documents`              | Full access to Google Docs       |

If a Google account is not connected, protected endpoints return:

```json
{
  "detail": "Google account not connected."
}
```

with HTTP status `401`.

---

## 8. Error Handling

The API uses a centralized error handler that translates Google API and authentication errors into standard HTTP responses.

### Common HTTP Status Codes

| Status | Meaning                | When It Occurs                                                   |
|--------|------------------------|------------------------------------------------------------------|
| 200    | OK                     | Request completed successfully                                   |
| 201    | Created                | Resource created successfully (Sheets, Docs)                     |
| 307    | Temporary Redirect     | Redirect to Google OAuth consent screen                          |
| 400    | Bad Request            | Invalid request parameters or malformed Google API request       |
| 401    | Unauthorized           | No connected account, expired token, or revoked authorization    |
| 403    | Forbidden              | Missing OAuth scopes or insufficient Google API permissions      |
| 404    | Not Found              | Requested Google resource does not exist                         |
| 422    | Unprocessable Entity   | Request body validation failure (missing required fields)        |
| 429    | Too Many Requests      | Google API rate limit exceeded                                   |
| 500    | Internal Server Error  | Unexpected server-side error                                     |
| 502    | Bad Gateway            | Unclassified Google API error                                    |
| 503    | Service Unavailable    | Cannot reach Google servers (network issue)                      |

### Error Response Format

All error responses follow this structure:

```json
{
  "detail": "Description of the error."
}
```

### Error Scenarios

| Scenario                        | Status | Response Detail                                                                        |
|---------------------------------|--------|----------------------------------------------------------------------------------------|
| No Google account connected     | 401    | `Google account not connected.`                                                        |
| Expired or revoked refresh token| 401    | `Your Google authorisation has been revoked or the refresh token has expired...`        |
| Google API returns 401          | 401    | `Google API returned 401 Unauthorized. Your access token may be invalid...`            |
| Missing permissions or scopes   | 403    | `Permission denied by Google API: <reason>. Make sure the required OAuth scopes were granted.` |
| Google resource not found       | 404    | `Google resource not found: <reason>`                                                  |
| Invalid API request             | 400    | `Google API bad request: <reason>`                                                     |
| Rate limit exceeded             | 429    | `Google API rate limit exceeded. Please try again later.`                              |
| Network connectivity failure    | 503    | `Could not reach Google's servers. Please try again later.`                            |
| Unclassified Google API error   | 502    | `Google API error <status>: <reason>`                                                  |
| Unexpected internal error       | 500    | `An unexpected error occurred: <details>`                                              |

---

## 9. Database Overview

The application uses SQLite as the database with SQLAlchemy ORM. Two tables are created automatically on application startup.

### users

Stores basic user information obtained from Google's UserInfo endpoint during OAuth callback.

| Column | Type    | Constraints            | Description           |
|--------|---------|------------------------|-----------------------|
| id     | Integer | Primary Key, Auto-Incr | Unique user ID        |
| email  | String  | Unique, Not Null       | User email address    |
| name   | String  | --                     | User display name     |

### google_tokens

Stores the OAuth credentials linked to a user. Each user has at most one connected Google account.

| Column        | Type     | Constraints                       | Description                          |
|---------------|----------|-----------------------------------|--------------------------------------|
| id            | Integer  | Primary Key, Auto-Incr            | Unique token record ID              |
| user_id       | Integer  | Foreign Key (users.id), Unique    | Associated user                     |
| google_email  | String   | --                                | Google account email                |
| access_token  | String   | --                                | OAuth access token                  |
| refresh_token | String   | --                                | OAuth refresh token                 |
| token_expiry  | DateTime | --                                | Access token expiration timestamp   |
| scopes        | String   | --                                | Comma-separated list of scopes      |

**Relationship:** Each `users` record has at most one associated `google_tokens` record (one-to-one).

---

## 10. Token Lifecycle

### Initial Login

1. The user calls `GET /auth/login`.
2. The server generates a PKCE code verifier and challenge, stores them in the session cookie, and redirects to Google.
3. After the user grants consent, Google redirects to `GET /auth/callback`.
4. The server exchanges the authorization code (with the PKCE verifier) for an access token and a refresh token.

### Storage

Both the access token and refresh token are stored in the `google_tokens` table along with the token expiry timestamp and granted scopes.

### Automatic Refresh

Before every Google API call, the token manager checks if the access token has expired. If it has:

1. The refresh token is sent to Google's token endpoint.
2. A new access token is received.
3. The new access token and updated expiry are persisted to the database.

This process is transparent to the API consumer.

### Revocation

When `DELETE /auth/disconnect` is called:

1. The access token is sent to Google's revocation endpoint (`https://oauth2.googleapis.com/revoke`).
2. If the access token revocation fails, the refresh token is sent instead.
3. Regardless of the revocation result, the token record is deleted from the local database.

---

## 11. Complete API Workflow

The following describes the typical end-to-end usage of the API:

```
Step 1:  GET /auth/login
         User is redirected to Google and grants consent.

Step 2:  GET /auth/callback (automatic redirect from Google)
         Tokens are stored. Account is connected.

Step 3:  GET /auth/status
         Verify the account is connected and scopes are granted.

Step 4:  GET /drive/files
         List files from the connected Google Drive.

Step 5:  POST /drive/upload?file_path=/path/to/file.pdf
         Upload a local file to Google Drive.

Step 6:  POST /sheets/create
         Body: { "title": "Sales Report" }
         Create a new spreadsheet.

Step 7:  GET /sheets/read/{spreadsheet_id}?range=Sheet1!A1:D10
         Read data from the created spreadsheet.

Step 8:  PUT /sheets/update/{spreadsheet_id}
         Body: { "range_": "Sheet1!A1:B2", "values": [["X", "Y"], [1, 2]] }
         Write data to the spreadsheet.

Step 9:  POST /docs/create
         Body: { "title": "Meeting Notes" }
         Create a new document.

Step 10: PUT /docs/update/{document_id}
         Body: { "requests": [{ "insertText": { "location": { "index": 1 }, "text": "Notes\n" } }] }
         Insert text into the document.

Step 11: DELETE /auth/disconnect
         Revoke the token and remove stored credentials.

Step 12: GET /auth/status
         Confirm the account is disconnected.
```

---

## 12. Security Considerations

### OAuth 2.0 with PKCE

The application uses the Authorization Code flow with PKCE (S256 method). PKCE prevents authorization code interception attacks by requiring a dynamically generated code verifier that is never transmitted over the redirect.

### Least Privilege Scopes

Only the scopes required for Drive, Sheets, and Docs operations are requested. The `drive.file` scope restricts Drive access to files created or opened by this application rather than granting access to the entire Drive.

### Secure Token Storage

Access tokens and refresh tokens are stored in the SQLite database. The database file should be protected with appropriate file system permissions in production deployments.

### Session Security

The PKCE code verifier and OAuth state parameter are stored in a signed session cookie using Starlette's `SessionMiddleware`. The cookie is signed with a `SECRET_KEY` environment variable, preventing tampering.

### Automatic Token Refresh

Expired access tokens are refreshed transparently before every API call. This eliminates the risk of failed operations due to stale tokens.

### Token Revocation

The disconnect endpoint revokes tokens at Google's servers in addition to deleting them locally. This ensures that tokens cannot be reused even if the database is compromised.

### User Isolation

A FastAPI dependency function resolves the currently connected Google account from the database. Each API request operates exclusively on the authenticated user's Google resources.

---

## 13. Testing

The API can be tested using any of the following methods:

### Swagger UI

FastAPI provides an interactive API documentation interface at:

```
http://localhost:8000/docs
```

All endpoints can be tested directly from the browser.

### ReDoc

An alternative read-only documentation interface is available at:

```
http://localhost:8000/redoc
```

### Postman

A Postman collection is provided in the `postman/` directory. Import it into Postman to test all endpoints with pre-configured requests.

**Testing Sequence:**

1. Open `GET /auth/login` in a browser to authenticate.
2. After authentication, use Swagger UI or Postman to call the remaining endpoints.
3. Verify `GET /auth/status` returns `connected: true`.
4. Test Drive, Sheets, and Docs endpoints.
5. Call `DELETE /auth/disconnect` and verify `GET /auth/status` returns `connected: false`.

---

## 14. Conclusion

This API provides a complete backend integration with Google Workspace services through OAuth 2.0. It handles the full authentication lifecycle, supports operations on Google Drive, Sheets, and Docs, and manages token storage and refresh automatically. The centralized error handling ensures that all Google API failures are translated into clear, actionable HTTP responses.

The modular architecture separates routing, business logic, data models, and configuration into distinct layers, making the codebase maintainable and extensible.
