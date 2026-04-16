from app.database.session import engine
from app.database.base import Base
from app.database.models import person, meal_authorization

def init_db():
    Base.metadata.create_all(bind=engine)
