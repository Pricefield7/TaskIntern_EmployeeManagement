# PeopleFlow API

## Requirements
- Python 3.11+
- PostgreSQL 15+

## Local setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Set your PostgreSQL URL and a long random JWT secret in `.env`, then create the database.

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/api/v1/docs  
Health: http://localhost:8000/health

## First platform administrator

After migrations, run `python -m scripts.create_super_admin` from this directory. The script prompts for credentials and does not store a default password.

## Tests

```bash
pytest
```

Do not commit `.env` or production credentials. Tenant scope comes from the authenticated user's company membership. Only `super_admin` can access `/api/v1/admin/companies`. Company onboarding creates a company and its first administrator in one transaction. Access tokens are short-lived; refresh-token rotation and revocation remain production-hardening work.
