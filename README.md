# AnchorQA

A backend service where users upload documents, ask questions, and get answers grounded in those documents, with citations.

> **Status: in development.** Accounts and login are being built now. Document upload, search and cited answers are not implemented yet.

## Progress

- [x] Registration with email verification
- [x] Login with access and refresh tokens
- [x] Password reset by email
- [ ] Automated tests
- [ ] Token refresh and logout
- [ ] Document upload, text extraction and chunking
- [ ] Embeddings and vector search
- [ ] Answers with citations

## Tech stack

- **API:** Python 3.13, FastAPI, Pydantic
- **Database:** PostgreSQL with pgvector, SQLAlchemy, Alembic
- **Cache:** Redis over TLS
- **Security:** Argon2 password hashing, JWT
- **Email:** SendGrid, SMTP or console output
- **Code quality:** Ruff, mypy (strict)

## Project structure

```text
app/
  routers/       HTTP endpoints
  schemas/       Request and response models
  services/      Business logic
  repositories/  Database queries
  models/        SQLAlchemy tables
  domain/        Internal data types
  core/          Config, security, database, cache, errors
alembic/         Database migrations
```

## Run it locally

You need Python 3.13+ and Docker.

1. Install the dependencies:

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root:

   ```ini
   ENV=development
   DB_USERNAME=postgres
   DB_PASSWORD=
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=anchor_qa
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_PASSWORD=
   JWT_ACCESS_SECRET=
   JWT_REFRESH_SECRET=
   ```

   The database and Redis passwords must match `compose.yaml`. Use a different long random value for each JWT secret.

3. Add the Redis TLS files to `certs/`: `redis_ca.pem`, `redis_server.crt`, `redis_server_private.key`, `redis_user.crt` and `redis_user_private.key`.

   <!-- TODO: add the commands you used to create these. -->

4. To print emails in the terminal instead of sending them, set `mail_provider = "console"` in `anchorqa.toml`.

5. Start the services, create the tables and run the API:

   ```bash
   docker compose up -d
   alembic upgrade head
   fastapi dev app/main.py
   ```

The API docs are at http://localhost:8000/docs.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/users` | Register |
| POST | `/api/v1/users/verification-code` | Send a new verification code |
| POST | `/api/v1/users/verify-email` | Verify an email address |
| POST | `/api/v1/users/request-password-reset` | Request a password reset |
| POST | `/api/v1/users/verify-password-reset` | Set a new password |
| POST | `/api/v1/auth/login` | Log in |
| GET | `/health` | Health check |

## Checks

```bash
ruff check app
mypy app
```

<!--
TODO: write this section in your own words, two or three sentences each.

## Design decisions

- Why PostgreSQL with pgvector instead of a separate vector database?
- Why is the refresh token stored as a hash, and in an HttpOnly cookie?
- Why does each chunk store user_id as well as document_id?
- What would you do differently at a larger scale?
-->
