from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.testing import db_spec

from app import schemas, models
from app.database import get_db

router = APIRouter(prefix="/specifications", tags=["规格"])
#规格档案API
@router.get("/", response_model=List[schemas.Specification])
def read_specs(db: Session = Depends(get_db)):
    return db.query(models.SpecificationModel).order_by(models.SpecificationModel.sort_order).all()

@router.get("/{spec_id}", response_model=schemas.Specification)
def read_spec(spec_id: int, db: Session = Depends(get_db)):
    db_spec= db.query(models.SpecificationModel).filter(models.SpecificationModel.id == spec_id).first()
    if not db_spec:
        raise HTTPException(status_code=404, detail="规格不存在")
    return db_spec

@router.post("/", response_model=schemas.Specification)
def create_spec(spec: schemas.SpecificationCreate, db: Session = Depends(get_db)):
    db_spec = models.SpecificationModel(**spec.dict())
    db.add(db_spec)
    db.commit()
    db.refresh(db_spec)
    return db_spec

@router.put("/{spec_id}", response_model=schemas.Specification)
def update_spec(spec_id: int, spec: schemas.SpecificationCreate, db: Session = Depends(get_db)):
    db_spec = db.query(models.SpecificationModel).filter(models.SpecificationModel.id == spec_id).first()
    if not db_spec:
        raise HTTPException(status_code=404, detail="规格不存在")
    for key, value in spec.dict().items():
        setattr(db_spec, key, value)
    db.commit()
    db.refresh(db_spec)
    return db_spec

@router.delete("/{spec_id}")
def delete_spec(spec_id: int, db: Session = Depends(get_db)):
    products = db.query(models.ProductModel).filter(models.ProductModel.spec_id == spec_id).all()
    for p in products:
        p.spec_id = None
    db.commit()

    db_spec = db.query(models.SpecificationModel).filter(models.SpecificationModel.id == spec_id).first()
    if db_spec:
        db.delete(db_spec)
        db.commit()
    return {"ok": True}