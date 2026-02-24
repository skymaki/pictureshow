from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas, models
from app.database import get_db

router = APIRouter(prefix="/categories", tags=["分类"])

@router.get("/", response_model=List[schemas.Category])
def read_categories(db: Session = Depends(get_db)):
    return db.query(models.CategoryModel).order_by(models.CategoryModel.sort_order).all()

@router.get("/{category_id}", response_model=schemas.Category)
def read_category(category_id: int, db: Session = Depends(get_db)):
    db_category = db.query(models.CategoryModel).filter(models.CategoryModel.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return db_category

@router.post("/", response_model=schemas.Category)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    db_category = models.CategoryModel(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.put("/{category_id}", response_model=schemas.Category)
def update_category(category_id: int, category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    db_category = db.query(models.CategoryModel).filter(models.CategoryModel.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="分类不存在")
    for key, value in category.dict().items():
        setattr(db_category, key, value)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    # 先解除商品引用
    products = db.query(models.ProductModel).filter(models.ProductModel.category_id == category_id).all()
    for p in products:
        p.category_id = None
    db.commit()

    db_category = db.query(models.CategoryModel).filter(models.CategoryModel.id == category_id).first()
    if db_category:
        db.delete(db_category)
        db.commit()
    return {"ok": True}