from __future__ import annotations
import os
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

def _build_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    if url:
        return url
    db_path = os.path.join(os.path.dirname(__file__), "screening.db")
    db_path = os.path.abspath(db_path)
    return f"sqlite:///{db_path}"

def build_engine(database_url: str | None = None, **kwargs) -> Engine:
    url = database_url or _build_database_url()
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(url, connect_args=connect_args, **kwargs)

engine = build_engine()
