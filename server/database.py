import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def get_database_url() -> str:
    # Place DB file alongside this module to avoid CWD issues (OneDrive paths, etc.)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "trips.db")
    return f"sqlite:///{db_path}"


def init_engine_and_session():
    engine = create_engine(get_database_url(), connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine, SessionLocal


def get_session(SessionLocal):
    return SessionLocal() 