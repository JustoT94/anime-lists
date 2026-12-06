# Anime Lists Backend
Backend API for the Anime Lists project built with Flask, featuring JWT authentication, role-based access control, paginated anime entries, and database migrations.

## How to run this app (quick start)
For this project, use Docker Compose to run the app.

- Follow Running with Docker Compose below.

- The venv / flask run path is mainly for local dev without Docker.

## Running with Docker Compose
### Prerequisites
- Docker and Docker Compose installed.

- Python is only required if you want to run the app locally without Docker.

### Environment variables
Both Docker Compose and local venv runs use environment variables loaded from a .env file (not committed to Git). Create .env in the project root from .env.example:

```bash
cp .env.example .env
Set at least these values in .env:

1. JWT_SECRET – secret key used to sign JWT tokens

2. SECRET_KEY – Flask secret key for session and security features

3. DATABASE_URL – used for non-Docker/local runs (for example, sqlite:///dev.db)

When running with Docker Compose, DATABASE_URL is set through docker-compose.yml and points to the db service using the hostname db.

## Start the app with Docker Compose
Clone the repository if you haven't already, open the project root, and start the containers:

```bash
git clone <YOUR_REPO_URL>
cd anime-lists
docker compose up --build

## Setup without Docker (virtualenv)
If you want to run the app directly on your machine without Docker:

1. Clone the repository and enter the project directory:

```bash
git clone <YOUR_REPO_URL>
cd anime-lists
2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
3. Install dependencies:

```bash
pip install -r requirements.txt
4. Ensure .env is configured (see Environment variables above), apply migrations if needed, and run the development server:

```bash
flask run
## Database migrations
Manage database schema changes with Flask-Migrate:

1. Initialize the migrations folder (only once per project):

```bash
flask db init
2. Generate a new migration after updating models:

```bash
flask db migrate -m "describe your change"
3. Apply pending migrations to the database:

```bash
flask db upgrade
## API Verification (Test Evidence)
Summary of curl verification against the backend endpoints:

Auth
- POST /login for useraye@example.com → 200 OK returning a JWT (sub: "6", role: "user").

- Request to a protected entry route with no Authorization header → 401 UNAUTHORIZED ({"code":"TOKEN_REQUIRED","message":"Token is required"}).

Ownership
- GET /anime-entries/6 with a valid token from owner useraye (user 6) → 200 OK with the entry payload.

- GET /anime-entries/6 with a valid token from a non-owner (user 7 or user 8) → 403 FORBIDDEN ({"code":"FORBIDDEN","message":"You do not have permission to view this anime entry"}).

Pagination
- GET /anime-entries?page=1&per_page=20 (valid token for user 6) → 200 OK with user 6’s entries (page:1, per_page:20, pages:1, total:2).

- GET /anime-entries?page=0&per_page=10 → 400 BAD REQUEST ({"code":"INVALID_PAGINATION","message":"Page and per_page must be positive integers, per_page max is 20"}); GET /anime-entries?page=999&per_page=10 → 200 OK ({"items":[],"page":999,"pages":1,"per_page":10,"total":2}).

Admin
/admin/ping is protected with @token_required and looks up the caller's User record from g.current_user_id:

- Missing user → 404 USER_NOT_FOUND

- Non-admin user → 403 FORBIDDEN ("Admin access required")

- Admin user → 200 OK ({"message":"admin access ok"})

- Live 200 OK admin verification is pending resolution of a local SQLite DB-path issue when promoting a user to role="admin".