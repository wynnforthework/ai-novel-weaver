from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from ...db.session import Base

class Inspiration(Base):
    __tablename__ = "inspirations"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    blueprint = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Inspiration(id={self.id}, idea='{self.idea[:30]}...')>" 