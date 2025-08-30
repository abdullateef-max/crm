from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
import datetime
from datetime import timezone

Base = declarative_base()

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, index=True)  # e.g., "telegram", "facebook"
    platform_user_id = Column(String, unique=True, index=True)
    display_name = Column(String)

    messages = relationship("Message", back_populates="contact")

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"))
    content = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(timezone.utc))
    direction = Column(String)  # "incoming" or "outgoing"

    contact = relationship("Contact", back_populates="messages")
