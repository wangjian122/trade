"""
数据库配置和模型定义
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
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
    turnover_rate = Column(Float, comment="换手率")
    pe_ratio = Column(Float, comment="市盈率-动态")
    pb_ratio = Column(Float, comment="市净率")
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
            'turnover_rate': self.turnover_rate,
            'pe_ratio': self.pe_ratio,
            'pb_ratio': self.pb_ratio,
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


# 股票分析结果表
class StockAnalysisResult(Base):
    __tablename__ = "stock_analysis_results"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(20), nullable=False, index=True, comment="股票代码")
    stock_name = Column(String(100), nullable=False, comment="股票名称")
    analysis_date = Column(String(20), nullable=False, index=True, comment="分析日期")
    
    # 热门概念判断
    is_hot_concept = Column(Boolean, default=False, comment="是否热门概念股")
    hot_concepts = Column(Text, comment="所属热门概念(逗号分隔)")
    hot_concept_top5_count = Column(Integer, default=0, comment="近两周前5次数")
    hot_concept_ranks = Column(String(100), comment="当天排名(逗号分隔)")
    hot_concept_reason = Column(String(200), comment="热门原因")
    
    # 板块信息
    board_name = Column(String(100), comment="所属板块")
    board_rank = Column(Integer, comment="板块排名")
    
    # 周线趋势分析
    week_trend_pass = Column(Boolean, default=False, comment="周线趋势是否通过")
    week_trend_reason = Column(Text, comment="周线趋势分析原因")
    week_volume_increase = Column(Boolean, comment="周线成交量是否上涨")
    week_price_increase = Column(Boolean, comment="周线涨幅是否上涨")
    week_wyckoff_pass = Column(Boolean, comment="周线是否符合威科夫定律")
    
    # 日线趋势分析
    day_trend_pass = Column(Boolean, default=False, comment="日线趋势是否通过")
    day_trend_reason = Column(Text, comment="日线趋势分析原因")
    day_has_benchmark_volume = Column(Boolean, comment="是否有标杆量能")
    day_benchmark_date = Column(String(20), comment="标杆量能日期")
    day_benchmark_ratio = Column(Float, comment="标杆量能倍数")
    day_volume_increase = Column(Boolean, comment="日线成交量是否上涨")
    day_price_increase = Column(Boolean, comment="日线涨幅是否上涨")
    day_wyckoff_pass = Column(Boolean, comment="日线是否符合威科夫定律")
    
    # 15分钟潮汐分析
    tide_pass = Column(Boolean, default=False, comment="潮汐分析是否通过")
    tide_reason = Column(Text, comment="潮汐分析原因")
    tide_max_volume = Column(Float, comment="当天15分钟最大成交量")
    tide_max_time = Column(String(20), comment="最大成交量时间")
    tide_volume_increase = Column(Boolean, comment="潮汐成交量是否上涨")
    tide_price_increase = Column(Boolean, comment="潮汐涨幅是否上涨")
    tide_wyckoff_pass = Column(Boolean, comment="潮汐是否符合威科夫定律")
    
    # 个股分析（同板块逻辑）
    stock_week_pass = Column(Boolean, default=False, comment="个股周线是否通过")
    stock_day_pass = Column(Boolean, default=False, comment="个股日线是否通过")
    stock_tide_pass = Column(Boolean, default=False, comment="个股潮汐是否通过")
    
    # 综合评分和结论
    total_score = Column(Integer, comment="综合评分(0-100)")
    pass_status = Column(String(20), comment="通过状态: passed/failed/warning")
    summary = Column(Text, comment="分析总结")
    advice = Column(Text, comment="操作建议")
    
    # 详细数据(JSON格式存储原始分析数据)
    detail_data = Column(Text, comment="详细分析数据(JSON)")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'analysis_date': self.analysis_date,
            'is_hot_concept': self.is_hot_concept,
            'hot_concepts': self.hot_concepts,
            'hot_concept_top5_count': self.hot_concept_top5_count,
            'hot_concept_ranks': self.hot_concept_ranks.split(',') if self.hot_concept_ranks else [],
            'hot_concept_reason': self.hot_concept_reason,
            'board_name': self.board_name,
            'board_rank': self.board_rank,
            'week_trend_pass': self.week_trend_pass,
            'week_trend_reason': self.week_trend_reason,
            'day_trend_pass': self.day_trend_pass,
            'day_trend_reason': self.day_trend_reason,
            'day_has_benchmark_volume': self.day_has_benchmark_volume,
            'tide_pass': self.tide_pass,
            'tide_reason': self.tide_reason,
            'stock_week_pass': self.stock_week_pass,
            'stock_day_pass': self.stock_day_pass,
            'stock_tide_pass': self.stock_tide_pass,
            'total_score': self.total_score,
            'pass_status': self.pass_status,
            'summary': self.summary,
            'advice': self.advice,
            'detail_data': self.detail_data,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }


# 营业部信息表
class TradingDepartment(Base):
    __tablename__ = "trading_departments"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    dept_code = Column(String(50), nullable=False, unique=True, index=True, comment="营业部代码")
    dept_name = Column(String(200), nullable=False, comment="营业部名称")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'dept_code': self.dept_code,
            'dept_name': self.dept_name,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }


# 营业部别名表 (通过dept_code关联，更稳定)
class DepartmentAlias(Base):
    __tablename__ = "department_aliases"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    dept_code = Column(String(50), nullable=False, index=True, comment="营业部代码")
    alias = Column(String(100), nullable=False, index=True, comment="别名")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'dept_code': self.dept_code,
            'alias': self.alias,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


# 营业部龙虎榜交易记录表
class DepartmentTradingRecord(Base):
    __tablename__ = "dept_trading_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    dept_code = Column(String(50), nullable=False, index=True, comment="营业部代码")
    dept_name = Column(String(200), comment="营业部名称")
    stock_code = Column(String(20), nullable=False, index=True, comment="股票代码")
    stock_name = Column(String(100), nullable=False, comment="股票名称")
    trade_date = Column(String(20), nullable=False, index=True, comment="交易日期")
    direction = Column(String(20), comment="买卖方向")
    rank = Column(Integer, comment="排名")
    buy_amount = Column(Float, comment="买入金额(万)")
    sell_amount = Column(Float, comment="卖出金额(万)")
    net_amount = Column(Float, comment="净额(万)")
    reason = Column(String(200), comment="上榜原因")
    change_percent = Column(Float, comment="当日涨跌幅")
    close_price = Column(Float, comment="收盘价")
    
    # 后续涨跌幅字段
    change_1d = Column(Float, comment="1日后涨跌幅")
    change_2d = Column(Float, comment="2日后涨跌幅")
    change_3d = Column(Float, comment="3日后涨跌幅")
    change_5d = Column(Float, comment="5日后涨跌幅")
    change_10d = Column(Float, comment="10日后涨跌幅")
    change_20d = Column(Float, comment="20日后涨跌幅")
    change_30d = Column(Float, comment="30日后涨跌幅")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="修改时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'dept_code': self.dept_code,
            'dept_name': self.dept_name,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'trade_date': self.trade_date,
            'direction': self.direction,
            'rank': self.rank,
            'buy_amount': self.buy_amount,
            'sell_amount': self.sell_amount,
            'net_amount': self.net_amount,
            'reason': self.reason,
            'change_percent': self.change_percent,
            'close_price': self.close_price,
            'change_1d': self.change_1d,
            'change_2d': self.change_2d,
            'change_3d': self.change_3d,
            'change_5d': self.change_5d,
            'change_10d': self.change_10d,
            'change_20d': self.change_20d,
            'change_30d': self.change_30d,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }


# 股票回测结果表（纪要回测）
class StockBacktestResult(Base):
    __tablename__ = "stock_backtest_results"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    stock_code = Column(String(20), nullable=False, index=True, comment="股票代码")
    stock_name = Column(String(100), nullable=False, comment="股票名称")
    start_date = Column(String(20), nullable=False, comment="回测开始日期")
    end_date = Column(String(20), nullable=False, comment="回测结束日期")
    
    # 收益指标
    initial_cash = Column(Float, comment="初始资金")
    final_value = Column(Float, comment="期末资产")
    total_return = Column(Float, comment="总收益率(%)")
    
    # 风险指标
    sharpe_ratio = Column(Float, comment="夏普比率")
    max_drawdown = Column(Float, comment="最大回撤(%)")
    max_drawdown_period = Column(Integer, comment="最大回撤持续天数")
    
    # 交易统计
    total_trades = Column(Integer, comment="总交易次数")
    win_trades = Column(Integer, comment="盈利次数")
    lose_trades = Column(Integer, comment="亏损次数")
    win_rate = Column(Float, comment="胜率(%)")
    
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    def to_dict(self):
        return {
            'id': self.id,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'initial_cash': self.initial_cash,
            'final_value': self.final_value,
            'total_return': self.total_return,
            'sharpe_ratio': self.sharpe_ratio,
            'max_drawdown': self.max_drawdown,
            'max_drawdown_period': self.max_drawdown_period,
            'total_trades': self.total_trades,
            'win_trades': self.win_trades,
            'lose_trades': self.lose_trades,
            'win_rate': self.win_rate,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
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

