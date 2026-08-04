<p align="center">
  <h1 align="center">🔐 Google Workspace Integration Using OAuth 2.0</h1>
  <p align="center">
    A secure FastAPI backend that integrates with Google Drive, Sheets, and Docs using OAuth 2.0 with PKCE.
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.139-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Google_OAuth_2.0-4285F4?logo=google&logoColor=white" alt="Google OAuth">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/License-MIT-yellow?logo=opensourceinitiative&logoColor=white" alt="License">
</p>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Folder Structure](#-folder-structure)
- [API Endpoints](#-api-endpoints)
- [Database Schema](#-database-schema)
- [Security](#-security)
- [Error Handling](#-error-handling)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Google Cloud Console Setup](#1--google-cloud-console-setup)
  - [Installation](#2--installation)
  - [Environment Variables](#3--environment-variables)
  - [Run the Server](#4--run-the-server)
- [Usage Workflow](#-usage-workflow)
- [Dependencies](#-dependencies)
- [Requirements Fulfilled](#-requirements-fulfilled)

---

## 🌐 Overview

This project is a **FastAPI backend** that allows users to securely connect their Google account via **OAuth 2.0** and interact with **Google Drive**, **Google Sheets**, and **Google Docs** APIs.

Users authenticate once through the Google consent screen. The application stores their tokens securely in an SQLite database and automatically refreshes expired access tokens — allowing uninterrupted API access until the user explicitly revokes authorization.

---

## 🏗 Architecture

```mermaid
flowchart TD
    A["👤 User"] --> B["GET /auth/login"]
    B --> C["🔑 Google OAuth 2.0 + PKCE"]
    C --> D["GET /auth/callback"]
    D --> E["💾 Token Storage (SQLite)"]
    E --> F["🔄 Token Refresh Manager"]
    F --> G["📁 Google Drive API"]
    F --> H["📊 Google Sheets API"]
    F --> I["📝 Google Docs API"]

    style A fill:#4285F4,stroke:#333,color:#fff
    style C fill:#EA4335,stroke:#333,color:#fff
    style E fill:#34A853,stroke:#333,color:#fff
    style F fill:#FBBC05,stroke:#333,color:#000
    style G fill:#4285F4,stroke:#333,color:#fff
    style H fill:#34A853,stroke:#333,color:#fff
    style I fill:#4285F4,stroke:#333,color:#fff
```

**How it works:**

1. The user visits `/auth/login` and is redirected to Google's OAuth consent screen.
2. Google redirects back to `/auth/callback` with an authorization code.
3. The backend exchanges the code for access and refresh tokens (using PKCE for security).
4. Tokens are stored in SQLite, linked to the authenticated user.
5. On every API call, the **Token Refresh Manager** checks if the access token is expired and refreshes it transparently.
6. The user can call Drive, Sheets, and Docs endpoints without re-authenticating.

---

## ✨ Features

### 🔐 Authentication
| Feature | Description |
|---|---|
| OAuth 2.0 Login | Redirects users to Google's consent screen |
| PKCE Flow | Proof Key for Code Exchange for enhanced security |
| Secure Token Storage | Access and refresh tokens stored in SQLite |
| Automatic Token Refresh | Expired access tokens are refreshed transparently |
| Connection Status Check | `GET /auth/status` to verify if an account is linked |
| Disconnect & Revoke | Revokes tokens at Google and deletes them locally |

### 📁 Google Drive
| Feature | Endpoint |
|---|---|
| List Files | `GET /drive/files` |
| Upload File | `POST /drive/upload` |

### 📊 Google Sheets
| Feature | Endpoint |
|---|---|
| Create Spreadsheet | `POST /sheets/create` |
| Read Spreadsheet | `GET /sheets/read/{spreadsheet_id}` |
| Update Spreadsheet | `PUT /sheets/update/{spreadsheet_id}` |

### 📝 Google Docs
| Feature | Endpoint |
|---|---|
| Create Document | `POST /docs/create` |
| Update Document | `PUT /docs/update/{document_id}` |

---

## 🛠 Tech Stack

| Category | Technology |
|---|---|
| Language | Python 3.11 |
| Framework | FastAPI |
| ORM | SQLAlchemy |
| Database | SQLite |
| Auth | Google OAuth 2.0 + PKCE |
| Google APIs | google-api-python-client, google-auth-oauthlib |
| Validation | Pydantic |
| Server | Uvicorn |

---

## 📁 Folder Structure

```
google-workspace-integration/
│
├── app/
│   ├── api/                        # FastAPI route handlers
│   │   ├── auth.py                 #   OAuth login, callback, status, disconnect
│   │   ├── drive.py                #   Drive file listing and upload
│   │   ├── sheets.py               #   Sheets create, read, update
│   │   └── docs.py                 #   Docs create and update
│   │
│   ├── core/                       # Application configuration and utilities
│   │   ├── config.py               #   Environment variable loading (Pydantic Settings)
│   │   └── exceptions.py           #   Centralized Google API error handling
│   │
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py                 #   User model
│   │   └── google_token.py         #   GoogleToken model (access/refresh tokens)
│   │
│   ├── schemas/                    # Pydantic request/response schemas
│   │   ├── docs.py                 #   Docs API schemas
│   │   └── sheets.py               #   Sheets API schemas
│   │
│   ├── services/                   # Business logic and Google API integration
│   │   ├── google_auth.py          #   OAuth Flow builder (PKCE-aware)
│   │   ├── token_manager.py        #   Credential retrieval and auto-refresh
│   │   ├── drive_service.py        #   Google Drive operations
│   │   ├── sheets_service.py       #   Google Sheets operations
│   │   └── docs_service.py         #   Google Docs operations
│   │
│   ├── database.py                 # SQLAlchemy engine, session, and Base
│   ├── dependencies.py             # FastAPI dependency injection (current user)
│   └── main.py                     # Application entry point and router registration
│
├── .env                            # Environment variables (not committed)
├── .env.example                    # Example environment configuration
├── .gitignore
├── requirements.txt                # Pinned Python dependencies
├── workspace.db                    # SQLite database (auto-created)
└── README.md
```

---

## 🔌 API Endpoints

### 🔐 Authentication

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/auth/login` | Redirects user to Google OAuth consent screen |
| `GET` | `/auth/callback` | Handles Google's redirect; stores tokens in the database |
| `GET` | `/auth/status` | Returns connection status and linked email |
| `DELETE` | `/auth/disconnect` | Revokes the Google token and deletes stored credentials |

### 📁 Google Drive

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/drive/files` | Lists the 20 most recently modified files |
| `POST` | `/drive/upload` | Uploads a local file to Google Drive |

### 📊 Google Sheets

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/sheets/create` | Creates a new empty spreadsheet |
| `GET` | `/sheets/read/{spreadsheet_id}` | Reads cell values from a given range |
| `PUT` | `/sheets/update/{spreadsheet_id}` | Writes cell values to a given range |

### 📝 Google Docs

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/docs/create` | Creates a new empty document |
| `PUT` | `/docs/update/{document_id}` | Applies batch update operations to a document |

> 📖 **Full interactive API documentation** is available at `http://localhost:8000/docs` (Swagger UI) once the server is running.

---

## 🗄 Database Schema

The application uses **SQLite** with **SQLAlchemy ORM**. Two tables are created automatically on startup:

### `users`

| Column | Type | Constraints |
|---|---|---|
| `id` | Integer | Primary Key, Auto Increment |
| `email` | String | Unique, Not Null |
| `name` | String | — |

### `google_tokens`

| Column | Type | Constraints |
|---|---|---|
| `id` | Integer | Primary Key, Auto Increment |
| `user_id` | Integer | Foreign Key → `users.id`, Unique, Not Null |
| `google_email` | String | — |
| `access_token` | String | — |
| `refresh_token` | String | — |
| `token_expiry` | DateTime | — |
| `scopes` | String | Comma-separated list of granted scopes |

```mermaid
erDiagram
    users ||--o| google_tokens : "has one"
    users {
        int id PK
        string email UK
        string name
    }
    google_tokens {
        int id PK
        int user_id FK
        string google_email
        string access_token
        string refresh_token
        datetime token_expiry
        string scopes
    }
```

---

## 🛡 Security

| Measure | Implementation |
|---|---|
| **OAuth 2.0 + PKCE** | Authorization Code flow with Proof Key for Code Exchange — prevents code interception attacks |
| **Refresh Token Support** | Long-lived refresh tokens enable persistent access without repeated logins |
| **Session Middleware** | Starlette's `SessionMiddleware` signs the cookie with a `SECRET_KEY` to protect the OAuth state and PKCE verifier |
| **Automatic Token Refresh** | The token manager transparently refreshes expired access tokens before every API call |
| **User Isolation** | A FastAPI dependency (`get_current_user_email`) ensures that each request acts only on the connected user's data |
| **Centralized Error Handling** | All Google API errors are caught, classified, and returned as proper HTTP responses |
| **Token Revocation** | The disconnect endpoint revokes the token at Google's servers before deleting it locally |

---

## ⚠️ Error Handling

The project uses a **centralized error handler** (`app/core/exceptions.py`) that translates raw Google API and authentication errors into clean FastAPI HTTP responses:

| Error Scenario | HTTP Status | Detail |
|---|---|---|
| No connected Google account | `401` | "Google account not connected." |
| Expired or revoked refresh token | `401` | "Your Google authorisation has been revoked..." |
| Google API returns `401 Unauthorized` | `401` | "Your access token may be invalid..." |
| Missing OAuth scopes / permission denied | `403` | "Permission denied by Google API..." |
| Google resource not found | `404` | "Google resource not found..." |
| Google API bad request | `400` | "Google API bad request..." |
| Google rate limit exceeded | `429` | "Google API rate limit exceeded..." |
| Network / transport error | `503` | "Could not reach Google's servers..." |
| Other Google API errors | `502` | "Google API error \<status\>: \<reason\>" |
| Unexpected / unknown error | `500` | "An unexpected error occurred..." |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+** installed
- A **Google Cloud Console** account
- **Git** installed

---

### 1. 🌩 Google Cloud Console Setup

Follow these steps to configure your Google Cloud project:

#### Step 1 — Create a Google Cloud Project
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Click the project dropdown at the top → **New Project**.
3. Enter a project name (e.g., `Workspace Integration`) and click **Create**.

#### Step 2 — Enable Required APIs
1. Navigate to **APIs & Services → Library**.
2. Search for and enable each of the following APIs:
   - ✅ **Google Drive API**
   - ✅ **Google Sheets API**
   - ✅ **Google Docs API**

#### Step 3 — Configure the OAuth Consent Screen
1. Go to **APIs & Services → OAuth consent screen**.
2. Select **External** as the user type (or **Internal** for Google Workspace organizations).
3. Fill in the required fields:
   - **App name**: `Workspace Integration`
   - **User support email**: Your email address
   - **Developer contact email**: Your email address
4. Click **Save and Continue**.

#### Step 4 — Add Scopes
1. On the **Scopes** page, click **Add or Remove Scopes**.
2. Add the following scopes:
   ```
   openid
   https://www.googleapis.com/auth/userinfo.email
   https://www.googleapis.com/auth/userinfo.profile
   https://www.googleapis.com/auth/drive.file
   https://www.googleapis.com/auth/spreadsheets
   https://www.googleapis.com/auth/documents
   ```
3. Click **Save and Continue**.

#### Step 5 — Add Test Users
1. On the **Test users** page, click **Add Users**.
2. Enter your Google email address.
3. Click **Save and Continue**.

#### Step 6 — Create OAuth Client Credentials
1. Go to **APIs & Services → Credentials**.
2. Click **Create Credentials → OAuth client ID**.
3. Select **Web application** as the application type.
4. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:8000/auth/callback
   ```
5. Click **Create**.
6. Copy the **Client ID** and **Client Secret** — you'll need these for the `.env` file.

---

### 2. 📦 Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd google-workspace-integration

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### 3. 🔧 Environment Variables

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with the values from the Google Cloud Console:

```env
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
DATABASE_URL=sqlite:///workspace.db
SECRET_KEY=your_random_secret_key_here
```

| Variable | Description |
|---|---|
| `GOOGLE_CLIENT_ID` | OAuth Client ID from Google Cloud Console |
| `GOOGLE_CLIENT_SECRET` | OAuth Client Secret from Google Cloud Console |
| `GOOGLE_REDIRECT_URI` | Must match the authorized redirect URI exactly |
| `DATABASE_URL` | SQLAlchemy database connection string |
| `SECRET_KEY` | Random string used to sign session cookies |

> 💡 **Tip:** Generate a secure `SECRET_KEY` with: `python -c "import secrets; print(secrets.token_hex(32))"`

---

### 4. ▶️ Run the Server

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

```
http://localhost:8000/docs
```

---

## 📘 Usage Workflow

After starting the server, follow this step-by-step flow to test the full integration:

| Step | Action | Endpoint |
|---|---|---|
| 1 | **Start the server** | `uvicorn app.main:app --reload` |
| 2 | **Open Swagger UI** | Visit `http://localhost:8000/docs` |
| 3 | **Authenticate with Google** | `GET /auth/login` — Follow the redirect and grant consent |
| 4 | **Check connection status** | `GET /auth/status` — Confirms the account is linked |
| 5 | **List Drive files** | `GET /drive/files` |
| 6 | **Upload a file** | `POST /drive/upload` — Provide a local file path |
| 7 | **Create a spreadsheet** | `POST /sheets/create` — Provide a title |
| 8 | **Read spreadsheet data** | `GET /sheets/read/{spreadsheet_id}` |
| 9 | **Update spreadsheet** | `PUT /sheets/update/{spreadsheet_id}` — Provide range and values |
| 10 | **Create a document** | `POST /docs/create` — Provide a title |
| 11 | **Update document** | `PUT /docs/update/{document_id}` — Provide batch update requests |
| 12 | **Disconnect account** | `DELETE /auth/disconnect` — Revokes access and clears tokens |

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `fastapi` | Web framework for building the REST API |
| `uvicorn` | ASGI server for running FastAPI |
| `sqlalchemy` | ORM for database operations |
| `pydantic` | Request/response validation |
| `pydantic-settings` | Environment variable management |
| `google-api-python-client` | Google Drive, Sheets, and Docs API client |
| `google-auth` | Google authentication library |
| `google-auth-oauthlib` | OAuth 2.0 flow integration |
| `requests` | HTTP client for token revocation calls |
| `starlette` | Session middleware for cookie-based session management |
| `python-dotenv` | Loading `.env` files |

---

## ✅ Requirements Fulfilled

| # | Requirement | Status |
|---|---|---|
| 1 | Google OAuth 2.0 Login with PKCE | ✅ |
| 2 | Request only required permissions | ✅ |
| 3 | Secure access and refresh token storage | ✅ |
| 4 | Automatic access token refresh | ✅ |
| 5 | List files from Google Drive | ✅ |
| 6 | Upload a file to Google Drive | ✅ |
| 7 | Create a Google Sheet | ✅ |
| 8 | Read data from a Google Sheet | ✅ |
| 9 | Update a Google Sheet | ✅ |
| 10 | Create a Google Doc | ✅ |
| 11 | Update a Google Doc | ✅ |
| 12 | Connection status check | ✅ |
| 13 | Disconnect and revoke access | ✅ |
| 14 | Authorization error handling | ✅ |
| 15 | API documentation (Swagger) | ✅ |
| 16 | Modular folder structure | ✅ |
| 17 | `.env.example` with configuration | ✅ |
| 18 | Database schema for Google connection | ✅ |
| 19 | User isolation (per-account access) | ✅ |

---

<p align="center">
  Built with ❤️ using <strong>FastAPI</strong> and <strong>Google APIs</strong>
</p>
