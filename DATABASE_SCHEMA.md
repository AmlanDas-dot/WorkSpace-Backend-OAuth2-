# Database Schema Documentation

## Overview

This document describes the database schema used by the
application to manage user authentication and Google OAuth
credential storage.

The application allows users to sign in via Google OAuth 2.0
and securely stores the associated tokens for subsequent
API access. The schema consists of two tables -- **users**
and **google_tokens** -- linked through a one-to-one
relationship.

---

## Database Technology

- **Database:** SQLite
- **ORM:** SQLAlchemy
- **Protocol:** OAuth 2.0
- **Provider:** Google

SQLite was chosen for its simplicity and zero-configuration
deployment. SQLAlchemy provides a Pythonic abstraction layer
over raw SQL, enabling clean model definitions and
relationship management.

---

## Table: users

Stores the core identity of each authenticated user.
A record is created when a user first signs in through
Google OAuth.

| Column | Type    | Constraints             |
|--------|---------|-------------------------|
| id     | Integer | Primary Key, Auto Incr. |
| name   | String  | --                      |
| email  | String  | Unique, Not Null        |

**Column details:**

- **id** -- Unique identifier for each user. Referenced
  as a foreign key by the `google_tokens` table.
- **name** -- Display name of the user.
- **email** -- Email address used for Google login.
  Marked as unique to prevent duplicate registrations.

---

## Table: google_tokens

Stores the Google OAuth credentials associated with each
user. These credentials are used to make authenticated
requests to Google APIs on behalf of the user.

| Column        | Type     | Constraints             |
|---------------|----------|-------------------------|
| id            | Integer  | Primary Key, Auto Incr. |
| user_id       | Integer  | Foreign Key (users.id)  |
| google_email  | String   | --                      |
| access_token  | Text     | --                      |
| refresh_token | Text     | --                      |
| token_expiry  | DateTime | --                      |
| scopes        | Text     | --                      |

**Column details:**

- **id** -- Unique identifier for each token record.
- **user_id** -- Foreign key linking to `users.id`.
- **google_email** -- Google account email linked to
  the token.
- **access_token** -- Short-lived token for API access.
  Must be refreshed periodically.
- **refresh_token** -- Long-lived token used to renew
  the access token.
- **token_expiry** -- Expiration timestamp of the
  access token.
- **scopes** -- OAuth scopes granted by the user during
  the consent flow.

---

## Table Relationship

The `users` and `google_tokens` tables share a
**one-to-one** relationship. Each user has exactly one
corresponding record in `google_tokens`, and each token
record belongs to exactly one user.

- **Foreign Key:** `google_tokens.user_id` references
  `users.id`.
- When a user authenticates, a single token record is
  created or updated in `google_tokens`.
- Deleting a user record cascades to remove the
  associated token record.

---

## Entity Relationship Diagram

```
+-----------------+         +--------------------+
|     users       |         |   google_tokens    |
+-----------------+         +--------------------+
| PK id       INT |--1---1--| PK id          INT |
|    name     STR |         | FK user_id     INT |
|    email    STR |         |    google_email STR|
+-----------------+         |    access_token TXT|
                            |    refresh_token TXT|
                            |    token_expiry  DT |
                            |    scopes       TXT|
                            +--------------------+

users.id (1) -------- (1) google_tokens.user_id
```

---

## OAuth Token Storage Workflow

1. **Authentication** -- The user signs in through
   Google OAuth 2.0. Google returns profile information,
   an access token, and a refresh token.

2. **User Record Creation** -- The application stores
   the user's name and email in the `users` table.
   If the user already exists (matched by email), the
   existing record is used.

3. **Token Storage** -- The access token, refresh token,
   token expiry, Google email, and granted scopes are
   stored in `google_tokens`, linked to the user via
   `user_id`.

4. **Pre-Request Validation** -- Before every API
   request, the application reads `token_expiry` from
   the database and checks whether the access token
   is still valid.

5. **Automatic Token Refresh** -- If the access token
   has expired, the application uses the stored
   `refresh_token` to request a new token from Google.
   This occurs transparently without user interaction.

6. **Database Update** -- The newly issued access token
   and its updated expiry timestamp are written back
   to `google_tokens`, replacing the previous values.

7. **Account Disconnection** -- When the user
   disconnects their Google account, the application
   revokes the tokens via Google's revocation endpoint
   and deletes the corresponding record from
   `google_tokens`.

---

## Security Considerations

- **No Hardcoded Tokens** -- OAuth tokens are never
  stored in source code or configuration files.
  All credentials are persisted exclusively in the
  database at runtime.

- **OAuth 2.0 with PKCE** -- The application uses
  Proof Key for Code Exchange (PKCE) to prevent
  authorization code interception attacks.

- **Minimal Re-Authentication** -- Refresh tokens
  eliminate the need for repeated user authentication.
  A single consent flow provides long-term access
  until the user explicitly revokes it.

- **Seamless Token Refresh** -- Automatic token
  renewal before API calls ensures an uninterrupted
  user experience without repeated sign-in prompts.

- **Scoped Access** -- Each API request operates
  strictly within the OAuth scopes granted by the
  authenticated user. The application accesses only
  the resources belonging to that user.
