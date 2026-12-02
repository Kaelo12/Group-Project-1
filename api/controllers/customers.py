from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import customers as model
from sqlalchemy.exc import SQLAlchemyError


def create(db: Session, request):
    new_item = model.Customer(
        name=request.name,
        email=request.email,
        phone=request.phone,
        address=request.address
    )

    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    return new_item


def read_all(db: Session):
    return db.query(model.Customer).all()


def read_one(db: Session, item_id):
    item = db.query(model.Customer).filter(
        model.Customer.id == item_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Id not found!")

    return item


def update(db: Session, item_id, request):
    item = read_one(db, item_id)

    try:
        update_data = request.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(item, key, value)

        db.commit()
        db.refresh(item)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    return item


def delete(db: Session, item_id):
    item = read_one(db, item_id)

    try:
        db.delete(item)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    return Response(status_code=status.HTTP_204_NO_CONTENT)