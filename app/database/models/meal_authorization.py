from sqlalchemy import Column, Integer, Boolean, ForeignKey, Date, String
from app.database.base import Base
from sqlalchemy import UniqueConstraint

class MealAuthorization(Base):
    __tablename__ = "meal_authorizations"
    
    __table_args__ = (
        UniqueConstraint("person_id", "date", name="uq_person_date"),
    )

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    date = Column(Date, nullable=False)
    weekday = Column(Integer)  # 0 = Monday
    allowed = Column(Boolean)
    valid = Column(Boolean, default=True)
    delivery_place = Column(String, nullable=True)