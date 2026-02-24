import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import engine, SessionLocal
from app.models import Base, CategoryModel, ColorModel, SpecificationModel, ProductModel

# 导入路由
from app.api import categories, colors, specifications, products, upload

# 生命周期：初始化数据
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 创建表
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 插入示例分类（如果为空）
    if db.query(CategoryModel).count() == 0:
        categories_data = [
            CategoryModel(name="箱包", description="各种背包、手提包", sort_order=1),
            CategoryModel(name="配饰", description="手表、首饰等", sort_order=2),
            CategoryModel(name="户外", description="水杯、装备等", sort_order=3),
            CategoryModel(name="数码", description="耳机、智能设备", sort_order=4),
        ]
        db.add_all(categories_data)
        db.commit()

    # 获取分类对象（用于商品关联）
    cat_box = db.query(CategoryModel).filter(CategoryModel.name == "箱包").first()
    cat_accessory = db.query(CategoryModel).filter(CategoryModel.name == "配饰").first()
    cat_outdoor = db.query(CategoryModel).filter(CategoryModel.name == "户外").first()
    cat_digital = db.query(CategoryModel).filter(CategoryModel.name == "数码").first()

    # 插入示例颜色
    if db.query(ColorModel).count() == 0:
        colors_data = [
            ColorModel(name="红色", code="#FF0000", sort_order=1),
            ColorModel(name="绿色", code="#00FF00", sort_order=2),
            ColorModel(name="蓝色", code="#0000FF", sort_order=3),
        ]
        db.add_all(colors_data)
        db.commit()

    # 插入示例规格
    if db.query(SpecificationModel).count() == 0:
        specs_data = [
            SpecificationModel(name="尺寸-S", value="S", sort_order=1),
            SpecificationModel(name="尺寸-M", value="M", sort_order=2),
            SpecificationModel(name="尺寸-L", value="L", sort_order=3),
            SpecificationModel(name="容量-ml", value="500ml", sort_order=4),
        ]
        db.add_all(specs_data)
        db.commit()

    # 插入示例商品
    if db.query(ProductModel).count() == 0:
        products_data = [
            ProductModel(
                name="经典双肩包",
                description="耐磨帆布材质，大容量设计",
                image_url="https://picsum.photos/id/1/400/400",
                category_id=cat_box.id if cat_box else None
            ),
            ProductModel(
                name="简约手表",
                description="皮质表带，矿物强化玻璃镜面",
                image_url="https://picsum.photos/id/21/400/400",
                category_id=cat_accessory.id if cat_accessory else None
            ),
            ProductModel(
                name="运动水杯",
                description="Tritan材质，防漏便携",
                image_url="https://picsum.photos/id/30/400/400",
                category_id=cat_outdoor.id if cat_outdoor else None
            ),
            ProductModel(
                name="无线耳机",
                description="蓝牙5.3，续航24小时",
                image_url="https://picsum.photos/id/26/400/400",
                category_id=cat_digital.id if cat_digital else None
            ),
        ]
        db.add_all(products_data)
        db.commit()

    db.close()
    yield

# 创建应用
app = FastAPI(title="商品展示API", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(categories.router)
app.include_router(colors.router)
app.include_router(specifications.router)
app.include_router(products.router)
app.include_router(upload.router)

# 启动（如果直接运行）
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)