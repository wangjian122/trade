"""
数据库配置和模型定义
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# 数据库配置
DATABASE_URL = "mysql+pymysql://root:123456789@localhost:3306/stock?charset=utf8mb4"

# 创建引擎
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# 概念板块表
class ConceptBoard(Base):
    __tablename__ = "concept_boards"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(20), nullable=False, index=True, comment="日期")
    board_name = Column(String(100), nullable=False, comment="板块名称")
    board_code = Column(String(50), nullable=False, comment="板块代码")
    rank = Column(Integer, comment="排名")
    change_percent = Column(Float, comment="涨跌幅")
    total_market_cap = Column(Float, comment="总市值")
    turnover_rate = Column(Float, comment="换手率")
    rise_count = Column(Integer, comment="上涨家数")
    fall_count = Column(Integer, comment="下跌家数")
    leading_stock = Column(String(100), comment="领涨股票")
    leading_stock_change = Column(Float, comment="领涨股票涨跌幅")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    is_deleted = Column(Boolean, default=False, comment="是否删除")
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'board_name': self.board_name,
            'board_code': self.board_code,
            'rank': self.rank,
            'change_percent': self.change_percent,
            'total_market_cap': self.total_market_cap,
            'turnover_rate': self.turnover_rate,
            'rise_count': self.rise_count,
            'fall_count': self.fall_count,
            'leading_stock': self.leading_stock,
            'leading_stock_change': self.leading_stock_change,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
            'is_deleted': self.is_deleted
        }


# 概念板块成分股表
class ConceptStock(Base):
    __tablename__ = "concept_stocks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(20), nullable=False, index=True, comment="日期")
    board_name = Column(String(100), nullable=False, index=True, comment="板块名称")
    stock_code = Column(String(20), nullable=False, comment="股票代码")
    stock_name = Column(String(100), nullable=False, comment="股票名称")
    rank = Column(Integer, comment="排名")
    latest_price = Column(Float, comment="最新价")
    change_percent = Column(Float, comment="涨跌幅")
    change_amount = Column(Float, comment="涨跌额")
    volume = Column(Float, comment="成交量")
    turnover = Column(Float, comment="成交额")
    amplitude = Column(Float, comment="振幅")
    high = Column(Float, comment="最高")
    low = Column(Float, comment="最低")
    open = Column(Float, comment="今开")
    close_yesterday = Column(Float, comment="昨收")
    volume_ratio = Column(Float, comment="量比")
    turnover_rate = Column(Float, comment="换手率")
    pe_ratio = Column(Float, comment="市盈率-动态")
    total_market_cap = Column(Float, comment="总市值")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    is_deleted = Column(Boolean, default=False, comment="是否删除")
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'board_name': self.board_name,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'rank': self.rank,
            'latest_price': self.latest_price,
            'change_percent': self.change_percent,
            'change_amount': self.change_amount,
            'volume': self.volume,
            'turnover': self.turnover,
            'amplitude': self.amplitude,
            'high': self.high,
            'low': self.low,
            'open': self.open,
            'close_yesterday': self.close_yesterday,
            'volume_ratio': self.volume_ratio,
            'turnover_rate': self.turnover_rate,
            'pe_ratio': self.pe_ratio,
            'total_market_cap': self.total_market_cap,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
            'is_deleted': self.is_deleted
        }


# 交易日历表
class TradingCalendar(Base):
    __tablename__ = "trading_calendar"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_date = Column(String(20), nullable=False, unique=True, index=True, comment="交易日期")
    is_trading_day = Column(Boolean, default=True, comment="是否交易日")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'trade_date': self.trade_date,
            'is_trading_day': self.is_trading_day,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }


def init_db():
    """初始化数据库"""
    # 创建数据库（如果不存在）
    from sqlalchemy import create_engine, text
    temp_engine = create_engine(
        "mysql+pymysql://root:123456789@localhost:3306/?charset=utf8mb4",
        isolation_level="AUTOCOMMIT"
    )
    
    try:
        with temp_engine.connect() as conn:
            conn.execute(text("CREATE DATABASE IF NOT EXISTS stock CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        print("数据库创建成功！")
    except Exception as e:
        print(f"数据库创建失败（可能已存在）: {e}")
    finally:
        temp_engine.dispose()
    
    # 创建所有表
    try:
        Base.metadata.create_all(bind=engine)
        print("数据表创建成功！")
    except Exception as e:
        print(f"数据表创建失败: {e}")
    
    print("数据库初始化完成！")


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass


if __name__ == "__main__":
    init_db()

