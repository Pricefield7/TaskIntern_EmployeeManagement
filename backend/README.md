# PeopleFlow API

## Setup

1. Create a PostgreSQL database and user.
2. Copy `.env.example` to `.env` and set a long random `JWT_SECRET_KEY` and a valid `DATABASE_URL`.
3. Create a virtual environment and install `requirements.txt`.
4. Apply Alembic migrations (migration setup is in progress).
5. Run `uvicorn app.main:app --reload` from the `backend` directory.

API docs: `/api/v1/docs` · Health: `/health`

Never commit `.env` or production credentials. The API uses tenant scope from the authenticated user; do not trust a company ID supplied by the browser.
