from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas, models
from app.database import get_db

router = APIRouter(prefix="/colors", tags=["颜色"])

@router.get("/", response_model=List[schemas.Color])
def read_colors(db: Session = Depends(get_db)):
    return db.query(models.ColorModel).order_by(models.ColorModel.sort_order).all()

@router.get("/{color_id}", response_model=schemas.Color)
def read_color(color_id: int, db: Session = Depends(get_db)):
    db_color = db.query(models.ColorModel).filter(models.ColorModel.id == color_id).first()
    if not db_color:
        raise HTTPException(status_code=404, detail="颜色不存在")
    return db_color

@router.post("/", response_model=schemas.Color)
def create_color(color: schemas.ColorCreate, db: Session = Depends(get_db)):
    db_color = models.ColorModel(**color.dict())
    db.add(db_color)
    db.commit()
    db.refresh(db_color)
    return db_color

@router.put("/{color_id}", response_model=schemas.Color)
def update_color(color_id: int, color: schemas.ColorCreate, db: Session = Depends(get_db)):
    db_color = db.query(models.ColorModel).filter(models.ColorModel.id == color_id).first()
    if not db_color:
        raise HTTPException(status_code=404, detail="颜色不存在")
    for key, value in color.dict().items():
        setattr(db_color, key, value)
    db.commit()
    db.refresh(db_color)
    return db_color

@router.delete("/{color_id}")
def delete_color(color_id: int, db: Session = Depends(get_db)):
    products = db.query(models.ProductModel).filter(models.ProductModel.color_id == color_id).all()
    for p in products:
        p.color_id = None
    db.commit()

    db_color = db.query(models.ColorModel).filter(models.ColorModel.id == color_id).first()
    if db_color:
        db.delete(db_color)
        db.commit()
    return {"ok": True}