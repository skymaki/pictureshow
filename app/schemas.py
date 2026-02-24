from typing import Optional, List
from pydantic import BaseModel
from typing import List

# 分类
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    sort_order: Optional[int] = 0

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: int
    class Config:
        from_attributes = True

# 颜色
class ColorBase(BaseModel):
    name: str
    code: Optional[str] = None
    sort_order: Optional[int] = 0

class ColorCreate(ColorBase):
    pass

class Color(ColorBase):
    id: int
    class Config:
        from_attributes = True

# 规格
class SpecificationBase(BaseModel):
    name: str
    value: Optional[str] = None
    sort_order: Optional[int] = 0

class SpecificationCreate(SpecificationBase):
    pass

class Specification(SpecificationBase):
    id: int
    class Config:
        from_attributes = True

#图片
class ProductImageBase(BaseModel):
    image_url: str
    sort_order: int = 0
    is_cover: bool = False

class ProductImageCreate(ProductImageBase):
    pass

class ProductImage(ProductImageBase):
    id: int
    product_id: int
    class Config:
        from_attributes = True
# 商品
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: str
    price: Optional[float] = None
    category_id: Optional[int] = None
    color_ids: List[int] = []
    spec_id: Optional[int] = None
    images: List[ProductImageCreate] = []

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int
    view_count: int = 0
    category: Optional[Category] = None
    colors: List[Color] = []
    spec: Optional[Specification] = None
    images: List[ProductImage] = []

    class Config:
        from_attributes = True