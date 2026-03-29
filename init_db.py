"""Create all database tables from SQLAlchemy models. Run from project root: python init_db.py"""

import app.models.domain  # noqa: F401 — registers models on Base.metadata

from app.db.session import Base, engine

Base.metadata.create_all(bind=engine)
print("Database tables created successfully for Nabu Logistics!")
