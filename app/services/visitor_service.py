from sqlalchemy.orm import Session

from app.models.visitor import Visitor


def get_or_create_by_phone(db: Session, name: str, phone: str) -> Visitor:
    visitor = db.query(Visitor).filter(Visitor.phone == phone).first()
    if not visitor:
        visitor = Visitor(name=name, phone=phone)
        db.add(visitor)
        db.flush()
    return visitor
