from sqlalchemy import Column, Integer, String, Boolean
from app.database.base import Base

class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, unique=True, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    role = Column(String, default="user")
    
    management_unit = Column(String, nullable=True)
    strategic_unit = Column(String, nullable=True)
    organizational_unit = Column(String, nullable=True)
    
    schedule = Column(String, nullable=True)
    start_time = Column(String, nullable=True)
    macro_start_schedule = Column(String, nullable=True)
    end_time = Column(String, nullable=True)
    macro_end_schedule = Column(String, nullable=True)
    
    cluster = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
     