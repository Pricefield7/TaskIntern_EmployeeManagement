# Database migrations

Run from the `backend` directory after configuring `.env`:

```bash
alembic upgrade head
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

The initial migration establishes the baseline schema from the SQLAlchemy models. Future schema changes should be generated, reviewed and committed as explicit Alembic revisions. Never edit an already-applied migration in a shared environment.
