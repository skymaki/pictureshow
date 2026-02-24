from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy import Boolean


# ------------------ 分类模型 ------------------
class CategoryModel(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0)  # 排序


# -------------------颜色档案模型-----------------------
class ColorModel(Base):
    __tablename__ = "colors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # 颜色名称，如“红色”
    code = Column(String(20), nullable=True)  # 颜色代码，如“#FF0000”
    sort_order = Column(Integer, default=0)

class ProductColorModel(Base):
    __tablename__ = "product_colors"
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    color_id = Column(Integer, ForeignKey("colors.id", ondelete="CASCADE"), primary_key=True)
# -------------------规格档案模型----------------------
class SpecificationModel(Base):
    __tablename__ = "specifications"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # 规格名称，如“大小”、“尺寸”
    value = Column(String(100), nullable=True)  # 规格值，如“L”、“160cm”
    sort_order = Column(Integer, default=0)


# -------------------图片模型-------------------
class ProductImageModel(Base):
    __tablename__ = "product_images"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(500), nullable=False)
    sort_order = Column(Integer, default=0)
    is_cover = Column(Boolean, default=False)

    product = relationship("ProductModel", back_populates="images")


# ------------------ 定义数据库模型 ------------------
class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=False)  # 存储商品图片URL
    images = relationship("ProductImageModel", back_populates="product", cascade="all, delete-orphan",
                          order_by="ProductImageModel.sort_order")
    price = Column(Float, nullable=True)  # 价格字段
    view_count = Column(Integer, default=0)  # 浏览量
    spec_id = Column(Integer, ForeignKey("specifications.id"), nullable=True)  # 关联规格档案
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)  # 允许无分类
    category = relationship("CategoryModel", backref="products")  # 建立关系
    colors = relationship("ColorModel", secondary="product_colors", backref="products")
    spec = relationship("SpecificationModel", backref="products")
