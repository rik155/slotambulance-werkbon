import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

url = os.getenv("DATABASE_URL", "sqlite:///./slotambulance.db")
if url.startswith("postgres://"):
    url = "postgresql://" + url[len("postgres://"):]
kwargs = {"pool_pre_ping": True}
if url.startswith("sqlite"):
    kwargs["connect_args"] = {"check_same_thread": False}
engine = create_engine(url, **kwargs)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()
