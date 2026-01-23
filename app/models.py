from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database import Base


class Webinar(Base):
    __tablename__ = "webinars"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    date = Column(String(10), nullable=False)  # ISO format YYYY-MM-DD
    time = Column(String(5), nullable=False)   # HH:MM format
    duration = Column(Integer, nullable=False)  # minutes
    max_participants = Column(Integer, nullable=True)
    link = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    registrations = relationship("Registration", back_populates="webinar", cascade="all, delete-orphan")

    @property
    def registration_count(self):
        return len(self.registrations)

    @property
    def is_full(self):
        if self.max_participants is None:
            return False
        return self.registration_count >= self.max_participants

    @property
    def is_past(self):
        webinar_datetime = datetime.fromisoformat(f"{self.date}T{self.time}")
        return webinar_datetime < datetime.now()

    @property
    def spots_left(self):
        if self.max_participants is None:
            return None
        return self.max_participants - self.registration_count


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    webinar_id = Column(Integer, ForeignKey("webinars.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    webinar = relationship("Webinar", back_populates="registrations")
