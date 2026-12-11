# db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DB_URL

# pool_pre_ping：取连接前先 ping 一下，解决「MySQL 8 小时空闲后连接失效」
engine = create_engine(
    DB_URL,
    pool_size=5,          # 池里常驻 5 个连接
    max_overflow=10,      # 忙时最多再临时开 10 个
    pool_recycle=3600,    # 连接活过 1 小时就重建，防止被服务端踢掉
    pool_pre_ping=True,
    echo=False,           # 调试时改 True，能看到每条 SQL
)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_session():
    """用 with get_session() as s: 拿到会话，退出时自动归还连接。"""
    return SessionLocal()
