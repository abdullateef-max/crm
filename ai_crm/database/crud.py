from sqlalchemy.orm import Session
from . import models

# Contact CRUD operations

def get_contact_by_platform_id(db: Session, platform: str, platform_user_id: str):
    return db.query(models.Contact).filter(models.Contact.platform == platform, models.Contact.platform_user_id == platform_user_id).first()

def create_contact(db: Session, platform: str, platform_user_id: str, display_name: str = "N/A"):
    db_contact = models.Contact(
        platform=platform,
        platform_user_id=platform_user_id,
        display_name=display_name
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def get_or_create_contact(db: Session, platform: str, platform_user_id: str, display_name: str = "N/A"):
    contact = get_contact_by_platform_id(db, platform, platform_user_id)
    if contact is None:
        contact = create_contact(db, platform, platform_user_id, display_name)
    return contact

# Message CRUD operations

def create_message(db: Session, contact_id: int, content: str, direction: str):
    db_message = models.Message(
        contact_id=contact_id,
        content=content,
        direction=direction
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message
