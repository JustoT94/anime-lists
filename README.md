# Anime Lists Backend

Backend for anime lists project.

## Setup

1. Clone the repo:
   ```bash
   git clone <YOUR_REPO_URL>
   cd anime-lists
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the app (development):
   ```bash
   flask run
   ```

## Environment variables

Create a `.env` file in the project root based on `.env.example`:

```bash
cp .env.example .env
```

## Database migrations

To set up and update the database schema:

1. Initialize migrations (only once per project):
   ```bash
   flask db init
   ```

2. Generate a migration after model changes:
   ```bash
   flask db migrate -m "describe your change"
   ```

3. Apply migrations:
   ```bash
   flask db upgrade
   ```

## API Verification Summary
This section documents how the Anime Lists backend was verified using real curl requests.


Authentication

POST /login for useraye@example.com → 200 OK with JWT (sub: "6", role "user").
POST /login for userbee@example.com → 200 OK with JWT (sub: "7", role "user").

AnimeEntry CRUD (Owner: user 6)

POST /anime-entries
Bad status: "watched" → 400 BAD REQUEST
{"code":"INVALID_STATUS","message":"Status must be one of: completed, dropped, on_hold, planning, watching"}
Valid body → 201 CREATED, creates AnimeEntry id: 6 for user_id: 6.
GET /anime-entries → 200 OK
items shows user 6’s entries; metadata: page:1, per_page:10, pages:1, total:2.
GET /anime-entries/6 as user 6 → 200 OK with full entry JSON.
PATCH /anime-entries/6 as user 6 (e.g. {"rating":10}) → 200 OK, rating updated.
DELETE /anime-entries/6 as user 6 → 204 NO CONTENT.
GET /anime-entries/6 after delete → 404 NOT FOUND
{"code":"ENTRY_NOT_FOUND","message":"Anime entry not found"}.

Ownership & Authorization

All of the following use valid JWTs for non-owner users:


GET /anime-entries/6 as user 7 and as user 8 → 403 FORBIDDEN
{"code":"FORBIDDEN","message":"You do not have permission to view this anime entry"}
PATCH /anime-entries/6 as user 7 → 403 FORBIDDEN
{"code":"FORBIDDEN","message":"You do not have permission to update this anime entry"}
DELETE /anime-entries/6 as user 7 → 403 FORBIDDEN
{"code":"FORBIDDEN","message":"You do not have permission to delete this anime entry"}

This confirms that a valid identity without ownership gets 403, not 404.


Authentication Errors (401)

All of these target an existing entry id:


No Authorization header → 401 UNAUTHORIZED
{"code":"TOKEN_REQUIRED","message":"Token is required"}
Authorization: Bearer invalid.token.here → 401 UNAUTHORIZED
{"code":"INVALID_TOKEN","message":"Invalid token"}
Valid owner token (useraye) → 200 OK with the entry.

This clearly separates:


401 = no/invalid identity
403 = valid identity, not allowed
200 = valid identity, allowed

Pagination

All requests use a valid token for user 6:


GET /anime-entries?page=1&per_page=20 → 200 OK
items includes user 6’s entries.
Metadata: page:1, per_page:20, pages:1, total:2.
GET /anime-entries?page=0&per_page=10 → 400 BAD REQUEST
{"code":"INVALID_PAGINATION","message":"Page and per_page must be positive integers, per_page max is 20"}
GET /anime-entries?page=999&per_page=10 → 200 OK
{"items":[],"page":999,"pages:1,"per_page":10,"total":2} (past-the-end page returns empty items with correct metadata).

Admin Route (Implementation Status)

/admin/ping is implemented as a protected endpoint:
Decorated with @token_required.
Looks up User from g.current_user_id.
Behavior in code:
Missing user → 404 USER_NOT_FOUND
Non-admin user → 403 FORBIDDEN with "Admin access required"
Admin user → 200 OK with {"message":"admin access ok"}
At the moment, local DB tooling for promoting a user to role="admin" is blocked by a SQLite DB-path issue, so live 200-admin verification will be re-run once that is resolved.

## Running with Docker Compose

### Prerequisites

- Docker and Docker Compose installed
- Python is only required if you want to run the app locally without Docker

### Environment variables

This project uses environment variables loaded from a `.env` file (not committed to Git).  
`.env.example` lists the required variables.

At minimum, set:

- `JWT_SECRET` – secret used to sign JWT tokens
- `SECRET_KEY` – Flask secret key for security-related features
- `DATABASE_URL` – used for non-Docker/local runs (for example: `sqlite:///dev.db`)

When using Docker Compose, `DATABASE_URL` is provided via `docker-compose.yml` and points to the `db` service using the hostname `db`.

### Start the app with Docker Compose

From the project root:

```bash
docker compose up --build