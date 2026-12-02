from sqlalchemy.orm import Session
from fastapi import HTTPException, Response, status
from sqlalchemy.exc import SQLAlchemyError
from ..models import promotions as model


def create(db: Session, request):
    new_item = model.Promotion(**request.model_dump())

    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    return new_item


def read_all(db: Session):
    return db.query(model.Promotion).all()


def read_one(db: Session, item_id):
    item = db.query(model.Promotion).filter(
        model.Promotion.id == item_id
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
