from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Text

Base = declarative_base()


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    destination = Column(String(255), nullable=False)
    start_date = Column(String(50), nullable=True)
    end_date = Column(String(50), nullable=True)
    budget = Column(String(50), nullable=True)
    interests = Column(String(512), nullable=True)
    mood = Column(String(50), nullable=True)
    data_json = Column(Text, nullable=True) 