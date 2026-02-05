from sqlalchemy import Column, Integer, String, Boolean
from database import Base
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    tag = Column(String, nullable=True)
    is_done = Column(Boolean, default=False, nullable=False)
    created_at = Column(String, nullable=False)  