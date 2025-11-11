from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from database import Base

class Advertisement(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    creation_date = Column(DateTime(timezone=True), server_default=func.now())
    owner = Column(String(100), nullable=False)

    def to_dict(self):
        """Метод для преобразования в словарь (как в Flask)"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'creation_date': self.creation_date.isoformat(),
            'owner': self.owner
        }