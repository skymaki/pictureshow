from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm import selectinload

from app import schemas, models
from app.database import get_db

router = APIRouter(prefix="/products", tags=["商品"])


# 获取全部商品
@router.get("/", response_model=List[schemas.Product])
def read_products(
        category_id: Optional[int] = None,
        color_id: Optional[int] = None,
        spec_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    query = db.query(models.ProductModel).options(
        selectinload(models.ProductModel.colors)  # 预加载颜色，避免 N+1
    )
    if category_id is not None:
        query = query.filter(models.ProductModel.category_id == category_id)
    if color_id is not None:
        query = query.join(models.ProductColorModel).filter(models.ProductColorModel.color_id == color_id)
    if spec_id is not None:
        query = query.filter(models.ProductModel.spec_id == spec_id)
    return query.offset(skip).limit(limit).all()


# 获取单一商品
@router.get("/{product_id}", response_model=schemas.Product)
def read_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.ProductModel).options(
        selectinload(models.ProductModel.images),
        selectinload(models.ProductModel.colors)  # 加载颜色
    ).filter(models.ProductModel.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")

    product.view_count += 1
    db.commit()
    return product


# 创建商品
@router.post("/", response_model=schemas.Product)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    if product.category_id is None:
        raise HTTPException(status_code=400, detail="必须选择商品分类")
    category = db.query(models.CategoryModel).filter(models.CategoryModel.id == product.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="指定的分类不存在")

    images_data = product.images  # 提取图片列表，并从 product 中移除，避免直接传给模型
    color_ids = product.color_ids  # 取出颜色ID列表

    # 创建商品基本对象
    product_data = product.dict()
    product_data.pop("images", None)
    product_data.pop("color_ids", None)

    db_product = models.ProductModel(**product_data)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    # 处理图片
    if images_data:
        save_product_images(db, db_product.id, images_data)
    else:
        # 如果没有图片，可以设置一个默认图片或报错
        raise HTTPException(status_code=400, detail="至少需要一张商品图片")

    # 保存颜色关联
    if color_ids:
        save_product_colors(db, db_product.id, color_ids)
    db.refresh(db_product)
    return db_product


@router.put("/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db)):
    db_product = db.query(models.ProductModel).filter(models.ProductModel.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="商品不存在")
    if product.category_id is None:
        raise HTTPException(status_code=400, detail="必须选择商品分类")
    category = db.query(models.CategoryModel).filter(models.CategoryModel.id == product.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="指定的分类不存在")
    for key, value in product.dict(exclude={"images", "color_ids"}).items():
        setattr(db_product, key, value)
    db.commit()
    # 处理图片
    images_data = product.images
    if images_data:
        save_product_images(db, product_id, images_data)
    else:
        db.query(models.ProductImageModel).filter(models.ProductImageModel.product_id == product_id).delete()
        db_product.image_url = None
        db.commit()

    # 处理颜色关联
    color_ids = product.color_ids
    save_product_colors(db, product_id, color_ids)  # 无论是否空，都会先清空再添加

    db.refresh(db_product)
    return db_product


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(models.ProductModel).filter(models.ProductModel.id == product_id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    return {"ok": True}


def save_product_images(db: Session, product_id: int, images_data: List[schemas.ProductImageCreate]):
    # 删除原有图片
    db.query(models.ProductImageModel).filter(models.ProductImageModel.product_id == product_id).delete()
    # 处理封面：确保只有一个封面
    cover_found = False
    for img_data in images_data:
        if img_data.is_cover:
            if cover_found:
                img_data.is_cover = False  # 只保留第一个封面
            else:
                cover_found = True
    # 创建新图片
    for img_data in images_data:
        db_image = models.ProductImageModel(
            product_id=product_id,
            image_url=img_data.image_url,
            sort_order=img_data.sort_order,
            is_cover=img_data.is_cover
        )
        db.add(db_image)
    db.commit()
    # 获取刚插入的图片列表，用于更新主表的 image_url
    images = db.query(models.ProductImageModel).filter(models.ProductImageModel.product_id == product_id).order_by(
        models.ProductImageModel.sort_order).all()
    # 确定主图 URL：取封面，如果没有封面取第一张
    main_image_url = None
    for img in images:
        if img.is_cover:
            main_image_url = img.image_url
            break
    if not main_image_url and images:
        main_image_url = images[0].image_url
    # 更新主表
    db_product = db.query(models.ProductModel).filter(models.ProductModel.id == product_id).first()
    if db_product:
        db_product.image_url = main_image_url
        db.commit()


def save_product_colors(db: Session, product_id: int, color_ids: List[int]):
    # 删除原有颜色关联
    db.query(models.ProductColorModel).filter(models.ProductColorModel.product_id == product_id).delete()
    # 添加新的颜色关联
    for color_id in color_ids:
        db.add(models.ProductColorModel(product_id=product_id, color_id=color_id))
    db.commit()
