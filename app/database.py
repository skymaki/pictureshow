# SQLAlchemy 核心组件
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

# ------------------ 数据库配置 ------------------
# 使用SQLite数据库，文件名为 products.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./products.db"
# 创建数据库引擎，check_same_thread=False是SQLite多线程访问所需
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# 声明基类
Base = declarative_base()

# ------------------ 依赖项：获取数据库会话 ------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()