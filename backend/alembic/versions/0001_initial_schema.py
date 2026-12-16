"""Create initial PeopleFlow schema.

Revision ID: 0001_initial_schema
Revises:
"""
from alembic import op
from app.core.database import Base
from app import models  # noqa: F401

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The first baseline creates the complete SQLAlchemy metadata.
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
