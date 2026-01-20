"""
纪要回测服务 - 基于潮汐定律和标杆量能的量化回测系统
作者: 高级量化交易策略师
日期: 2026-01-19
"""

import backtrader as bt
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from database import SessionLocal, StockBacktestResult
import logging

logger = logging.getLogger(__name__)


class TideLawStrategy(bt.Strategy):
    """
    潮汐定律策略 - 基于标杆量能和潮汐理论的交易策略
    
    核心理念：
    1. 量能标杆：成交量突破120日均量2倍的阳线为标杆
    2. 潮汐定律：价涨量增为多头潮汐，价涨量缩为空头信号
    3. 周期共振：周线趋势 + 日线标杆 + 分时潮汐
    """
    
    params = (
        ('volume_ma_period', 120),      # 量能均线周期
        ('volume_multiplier', 2.0),      # 标杆量能倍数
        ('ema_fast', 5),                 # 周线快速EMA
        ('ema_slow', 20),                # 周线慢速EMA
        ('pullback_days', 5),            # 回调确认天数
        ('max_positions', 3),            # 最大持仓数
        ('stop_loss_pct', 0.05),        # 止损百分比（破标杆开盘价）
        ('printlog', True),              # 是否打印日志
    )
    
    def __init__(self):
        """初始化策略指标"""
        # 价格数据
        self.dataclose = self.datas[0].close
        self.dataopen = self.datas[0].open
        self.datahigh = self.datas[0].high
        self.datalow = self.datas[0].low
        self.datavolume = self.datas[0].volume
        
        # 🔧 关键修复：保存每个 trade 的入场信息
        # key: trade 对象的 id, value: {size, value, price, date}
        self.trade_entry_info = {}
        
        # 技术指标
        # 日线：量能标杆相关
        self.volume_ma = bt.indicators.SimpleMovingAverage(
            self.datavolume, 
            period=self.params.volume_ma_period
        )
        
        # 周线：趋势过滤（需要周线数据）
        # 注意：这里使用日线数据模拟周线，实际应用中需要传入周线数据
        self.ema_fast = bt.indicators.ExponentialMovingAverage(
            self.dataclose, 
            period=self.params.ema_fast
        )
        self.ema_slow = bt.indicators.ExponentialMovingAverage(
            self.dataclose, 
            period=self.params.ema_slow
        )
        
        # 策略状态变量
        self.order = None                    # 当前订单
        self.buyprice = None                 # 买入价格
        self.buycomm = None                  # 买入手续费
        self.benchmark_open = None           # 标杆量能的开盘价（关键支撑位）
        self.benchmark_date = None           # 标杆出现日期
        self.in_pullback_period = False      # 是否在回调观察期
        self.pullback_count = 0              # 回调天数计数
        
        # 交易记录
        self.trades_log = []
        
    def notify_order(self, order):
        """订单状态通知"""
        if order.status in [order.Submitted, order.Accepted]:
            return
        
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    f'买入执行, 价格: {order.executed.price:.2f}, '
                    f'成本: {order.executed.value:.2f}, '
                    f'手续费: {order.executed.comm:.2f}'
                )
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
                
            elif order.issell():
                self.log(
                    f'卖出执行, 价格: {order.executed.price:.2f}, '
                    f'成本: {order.executed.value:.2f}, '
                    f'手续费: {order.executed.comm:.2f}'
                )
                
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('订单取消/保证金不足/拒绝')
            
        self.order = None
        
    def notify_trade(self, trade):
        """交易完成通知
        
        注意：此方法会被调用两次
        1. 买入时（trade.isclosed = False）：保存入场信息
        2. 卖出时（trade.isclosed = True）：计算收益并记录
        """
        
        # 🔧 关键修复：使用稳定的业务标识而不是对象ID
        # 因为 Backtrader 在买入和卖出时传入的是不同的对象实例
        # 我们使用 (入场日期 + 入场价格) 的组合作为唯一标识
        # 这个组合在同一笔交易中是不变的
        trade_key = (trade.dtopen, round(trade.price, 2))
        
        # 阶段1：买入时（交易开仓）
        if not trade.isclosed:
            # 保存入场信息（此时数据都是完整的）
            self.trade_entry_info[trade_key] = {
                'size': trade.size,           # 持仓数量
                'value': trade.value,         # 入场成本
                'price': trade.price,         # 入场价格
                'dtopen': trade.dtopen,       # 入场日期
            }
            self.log(f'✅ 买入阶段 - 保存入场信息:')
            self.log(f'   trade_key: {trade_key}')
            self.log(f'   入场日期: {bt.num2date(trade.dtopen).strftime("%Y-%m-%d")}')
            self.log(f'   入场价格: ¥{trade.price:.2f}')
            self.log(f'   持仓数量: {trade.size:.2f}')
            self.log(f'   入场成本: ¥{trade.value:.2f}')
            self.log(f'   手续费: ¥{abs(trade.pnlcomm):.2f}')
            return  # 买入阶段结束，等待卖出
            
        # 阶段2：卖出时（交易平仓）
        self.log(f'💰 卖出阶段 - 计算收益:')
        self.log(f'   trade_key: {trade_key}')
        self.log(f'   出场日期: {bt.num2date(trade.dtclose).strftime("%Y-%m-%d")}')
        
        # 从保存的字典中取出入场信息
        if trade_key not in self.trade_entry_info:
            self.log(f'❌ 错误：未找到 trade_key={trade_key} 的入场信息！')
            self.log(f'   当前保存的 trade_keys: {list(self.trade_entry_info.keys())}')
            # 尝试使用当前可能不准确的数据
            entry_info = {
                'size': 0,
                'value': 0,
                'price': trade.price,
                'dtopen': trade.dtopen
            }
        else:
            entry_info = self.trade_entry_info[trade_key]
            self.log(f'✅ 成功获取入场信息')
        
        # 提取入场数据
        entry_price = entry_info['price']
        position_size = abs(entry_info['size'])
        cost = abs(entry_info['value'])
        
        # 计算盈亏（含手续费）
        profit = trade.pnlcomm
        
        # 计算收益率
        if cost != 0:
            profit_pct = (profit / cost) * 100
        else:
            profit_pct = 0.0
            self.log(f'⚠️ 警告：入场成本为0，无法计算收益率')
        
        # 计算出场价格
        if position_size != 0:
            exit_price = entry_price + (profit / position_size)
        else:
            exit_price = entry_price
            self.log(f'⚠️ 警告：持仓数量为0，无法准确计算出场价格')
        
        # 打印交易统计
        self.log(f'📊 交易完成统计:')
        self.log(f'   入场日期: {bt.num2date(entry_info["dtopen"]).strftime("%Y-%m-%d")}')
        self.log(f'   出场日期: {bt.num2date(trade.dtclose).strftime("%Y-%m-%d")}')
        self.log(f'   入场价格: ¥{entry_price:.2f}')
        self.log(f'   出场价格: ¥{exit_price:.2f}')
        self.log(f'   持仓数量: {position_size:.2f}')
        self.log(f'   入场成本: ¥{cost:.2f}')
        self.log(f'   盈亏金额: ¥{profit:.2f}')
        self.log(f'   收益率: {profit_pct:.2f}%')
        self.log(f'   持仓天数: {trade.barlen}天')
        
        # 清理已完成的交易信息（节省内存）
        if trade_key in self.trade_entry_info:
            del self.trade_entry_info[trade_key]
            self.log(f'🗑️ 已清理 trade_key={trade_key} 的入场信息')
        
        # 记录到交易日志
        self.trades_log.append({
            'entry_date': bt.num2date(entry_info['dtopen']),
            'exit_date': bt.num2date(trade.dtclose),
            'entry_price': entry_price,  # 使用保存的入场价格
            'exit_price': exit_price,
            'profit': profit,
            'profit_pct': profit_pct,
            'bars': trade.barlen
        })
        self.log('=' * 60)
        
    def next(self):
        """策略核心逻辑 - 每个交易日执行一次"""
        
        # 记录当前状态
        self.log(f'收盘价: {self.dataclose[0]:.2f}, 成交量: {self.datavolume[0]:.0f}')
        
        # 如果有待处理订单，跳过
        if self.order:
            return
        
        # =========================
        # 第一步：周线趋势过滤
        # =========================
        weekly_trend_ok = self.ema_fast[0] > self.ema_slow[0]
        
        if not weekly_trend_ok:
            # 周线趋势不符，如果有持仓则减仓
            if self.position:
                self.log('周线趋势破坏，减仓')
                self.order = self.sell()
            return
        
        # =========================
        # 第二步：检测标杆量能
        # =========================
        # 标杆定义：
        # 1. 成交量 > 120日均量 * 2
        # 2. 阳线（收盘价 > 开盘价）
        # 3. 涨幅显著（至少2%）
        
        current_volume = self.datavolume[0]
        avg_volume = self.volume_ma[0]
        is_bullish = self.dataclose[0] > self.dataopen[0]
        
        # 防止除零错误
        if self.dataopen[0] == 0:
            change_pct = 0.0
        else:
            change_pct = (self.dataclose[0] - self.dataopen[0]) / self.dataopen[0] * 100
        
        # 防止avg_volume为0
        if avg_volume == 0:
            avg_volume = 1.0
        
        is_benchmark = (
            current_volume > avg_volume * self.params.volume_multiplier and
            is_bullish and
            change_pct >= 2.0
        )
        
        if is_benchmark and not self.in_pullback_period:
            # 发现标杆量能！记录关键信息
            self.benchmark_open = self.dataopen[0]  # 标杆开盘价 = 关键支撑位
            self.benchmark_date = self.datas[0].datetime.date(0)
            self.in_pullback_period = True
            self.pullback_count = 0
            
            self.log(
                f'🔥 发现标杆量能! 开盘价: {self.benchmark_open:.2f}, '
                f'成交量: {current_volume:.0f} (均量的 {current_volume/avg_volume:.1f}倍), '
                f'涨幅: {change_pct:.2f}%'
            )
            
            # 不在标杆当天买入（排除直线拉升），等回调确认
            return
        
        # =========================
        # 第三步：回调期观察（3-5天）
        # =========================
        if self.in_pullback_period:
            self.pullback_count += 1
            
            # 检查是否跌破标杆开盘价（支撑位破位）
            if self.dataclose[0] < self.benchmark_open:
                self.log('⚠️ 跌破标杆支撑位，取消观察')
                self.in_pullback_period = False
                self.benchmark_open = None
                return
            
            # 检查潮汐再现：再次放量且价格上涨
            # 潮汐定义：
            # 1. 成交量 > 前日成交量 * 1.3（再次放量）
            # 2. 价格上涨（收盘价 > 昨日收盘价）
            # 3. 不是天量暴涨（成交量 < 120日均量 * 3）
            
            tide_coming = (
                self.datavolume[0] > self.datavolume[-1] * 1.3 and
                self.dataclose[0] > self.dataclose[-1] and
                self.datavolume[0] < avg_volume * 3.0 and
                is_bullish
            )
            
            # 在3-5天的回调期内
            if 3 <= self.pullback_count <= self.params.pullback_days:
                if tide_coming and not self.position:
                    # 🌊 潮汐再现！满足入场条件
                    
                    # 检查持仓数量限制
                    # （注意：backtrader默认只支持单只股票，多股票需要cerebro.adddata多次）
                    if len(self.broker.positions) < self.params.max_positions:
                        self.log(
                            f'🌊 潮汐入场! 价格: {self.dataclose[0]:.2f}, '
                            f'成交量: {self.datavolume[0]:.0f}, '
                            f'距标杆: {self.pullback_count}天'
                        )
                        
                        # 计算买入数量（这里简化为固定资金）
                        # 实际应用中应该根据仓位管理规则计算
                        self.order = self.buy()
                        
                        # 重置观察期
                        self.in_pullback_period = False
            
            # 超过回调观察期，取消观察
            elif self.pullback_count > self.params.pullback_days:
                self.log('回调期结束，未出现潮汐信号')
                self.in_pullback_period = False
                self.benchmark_open = None
        
        # =========================
        # 第四步：持仓管理与出场
        # =========================
        if self.position:
            
            # 出场规则1：破位止损（跌破标杆开盘价）
            if self.benchmark_open and self.dataclose[0] < self.benchmark_open:
                self.log(f'🛑 破位止损! 当前: {self.dataclose[0]:.2f}, 标杆: {self.benchmark_open:.2f}')
                self.order = self.sell()
                return
            
            # 出场规则2：量价背离（天量滞涨）
            # 定义：成交量达到120日均量的3倍以上，但涨幅不足1%
            volume_surge = current_volume > avg_volume * 3.0
            price_stagnant = change_pct < 1.0
            
            if volume_surge and price_stagnant:
                self.log(f'⚠️ 量价背离（天量滞涨），卖出! 成交量: {current_volume:.0f}, 涨幅: {change_pct:.2f}%')
                self.order = self.sell()
                return
            
            # 出场规则3：弱势信号（放量下跌）
            volume_increase = self.datavolume[0] > self.datavolume[-1] * 1.5
            price_down = self.dataclose[0] < self.dataclose[-1]
            
            if volume_increase and price_down:
                self.log(f'⚠️ 放量下跌，弱势卖出!')
                self.order = self.sell()
                return
            
            # 出场规则4：努力与回报不符
            # 连续3天放量（量能持续增加），但涨幅不如前一波
            # （这里简化实现，实际需要更复杂的逻辑）
            
    def log(self, txt, dt=None):
        """日志输出函数"""
        if not self.params.printlog:
            return
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()} {txt}')
        
    def stop(self):
        """策略结束时调用"""
        final_value = self.broker.getvalue()
        self.log(f'(期末总资产: {final_value:.2f})', dt=self.datas[0].datetime.date(0))


class BacktestService:
    """回测服务类"""
    
    def __init__(self):
        self.db = SessionLocal()
        
    def get_stock_name(self, stock_code):
        """
        根据股票代码获取股票名称
        
        Args:
            stock_code: 股票代码（如 "000001"）
            
        Returns:
            str: 股票名称，如果获取失败返回代码本身
        """
        try:
            # 使用AkShare获取股票信息
            df = ak.stock_individual_info_em(symbol=stock_code)
            
            if df is not None and not df.empty:
                # 查找"股票简称"或"名称"字段
                name_row = df[df['item'].isin(['股票简称', '名称'])]
                if not name_row.empty:
                    stock_name = name_row.iloc[0]['value']
                    logger.info(f"获取股票名称成功: {stock_code} -> {stock_name}")
                    return stock_name
            
            logger.warning(f"未找到股票 {stock_code} 的名称")
            return stock_code
            
        except Exception as e:
            logger.error(f"获取股票名称失败: {e}")
            return stock_code
    
    def check_hot_concept_trend(self, stock_code, query_date):
        """
        检查股票所属板块是否是热门板块（双重判断）
        
        判断逻辑（满足任意一个即为热门）：
        1. 当天判断：该板块今天是否在前10名（捕捉爆发性热点）
        2. 趋势判断：该板块近两周是否经常进入前5（>=3次）（捕捉持续热点）
        
        Args:
            stock_code: 股票代码
            query_date: 查询日期（回测当天）
            
        Returns:
            dict: {
                'is_hot_trend': bool,  # 是否热门（满足任意条件）
                'top5_count': int,     # 近两周前5次数
                'current_rank': int,   # 当天排名
                'board_name': str,     # 板块名称
                'score': int,          # 得分
                'hot_reason': str      # 热门原因
            }
        """
        try:
            from database import ConceptStock, ConceptBoard
            from datetime import datetime, timedelta
            from sqlalchemy import and_
            
            # 1. 获取股票所属板块
            # 方式1: 从数据库查询（如果之前有初始化成分股）
            stock_info = self.db.query(ConceptStock).filter(
                ConceptStock.stock_code == stock_code
            ).first()
            
            board_name = None
            if stock_info:
                board_name = stock_info.board_name
            
            # 方式2: 如果数据库没有，从AkShare获取
            if not board_name:
                try:
                    df = ak.stock_individual_info_em(symbol=stock_code)
                    if df is not None and not df.empty:
                        concept_row = df[df['item'] == '所属概念']
                        if not concept_row.empty:
                            concepts = concept_row.iloc[0]['value']
                            # 取第一个概念作为主板块
                            board_name = concepts.split('，')[0] if concepts else None
                except Exception as e:
                    logger.warning(f"从AkShare获取板块信息失败: {e}")
            
            if not board_name:
                logger.warning(f"股票 {stock_code} 未找到所属板块")
                return {
                    'is_hot_trend': False,
                    'top5_count': 0,
                    'current_rank': None,
                    'board_name': None,
                    'score': 0,
                    'hot_reason': '未找到所属板块'
                }
            
            # 2. 判断条件A：当天是否在前10名（爆发性热点）
            board_today = self.db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.board_name == board_name,
                    ConceptBoard.date == query_date,
                    ConceptBoard.is_deleted == False
                )
            ).first()
            
            current_rank = None
            is_hot_today = False
            if board_today:
                current_rank = board_today.rank
                if current_rank <= 10:
                    is_hot_today = True
            
            # 3. 判断条件B：近两周是否经常前5（持续热点）
            # 计算近两周日期范围
            if isinstance(query_date, str):
                end_date = datetime.strptime(query_date, '%Y-%m-%d')
            else:
                end_date = query_date
            
            start_date = end_date - timedelta(days=14)
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            # 查询该板块近两周的排名数据（只统计前5名）
            top5_count = self.db.query(ConceptBoard).filter(
                ConceptBoard.board_name == board_name,
                ConceptBoard.date >= start_date_str,
                ConceptBoard.date <= end_date_str,
                ConceptBoard.rank <= 5
            ).count()
            
            is_hot_trend = top5_count >= 3
            
            # 4. 综合判断（满足任意一个即为热门）
            is_hot = is_hot_today or is_hot_trend
            score = 20 if is_hot else 0
            
            # 5. 确定热门原因
            if is_hot_today and is_hot_trend:
                hot_reason = '🔥🔥 今天热门 + 持续热门'
            elif is_hot_today:
                hot_reason = f'🔥 今天排名第{current_rank}（爆发性热点）'
            elif is_hot_trend:
                hot_reason = f'📈 近两周前5共{top5_count}次（持续热点）'
            else:
                hot_reason = '普通板块'
            
            logger.info(
                f"股票 {stock_code} 所属板块 '{board_name}' - "
                f"当天排名: {current_rank if current_rank else '未上榜'}, "
                f"近两周前5次数: {top5_count}次, "
                f"判断: {hot_reason}"
            )
            
            return {
                'is_hot_trend': is_hot,
                'top5_count': top5_count,
                'current_rank': current_rank,
                'board_name': board_name,
                'score': score,
                'hot_reason': hot_reason
            }
            
        except Exception as e:
            logger.error(f"检查热门概念趋势失败: {e}", exc_info=True)
            return {
                'is_hot_trend': False,
                'top5_count': 0,
                'current_rank': None,
                'board_name': None,
                'score': 0,
                'hot_reason': f'检查失败: {str(e)}'
            }
        
    def get_stock_data(self, stock_code, start_date, end_date):
        """
        获取股票数据
        
        Args:
            stock_code: 股票代码（如 "000001"）
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            pandas.DataFrame: 包含OHLCV数据
        """
        try:
            # 使用AkShare获取日线数据
            df = ak.stock_zh_a_hist(
                symbol=stock_code,
                period="daily",
                start_date=start_date.replace("-", ""),
                end_date=end_date.replace("-", ""),
                adjust="qfq"  # 前复权
            )
            
            if df is None or df.empty:
                logger.warning(f"股票 {stock_code} 无数据")
                return None
            
            # 重命名列以符合backtrader要求
            df.rename(columns={
                '日期': 'datetime',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount'
            }, inplace=True)
            
            # 转换日期格式
            df['datetime'] = pd.to_datetime(df['datetime'])
            df.set_index('datetime', inplace=True)
            
            # 选择必要的列
            df = df[['open', 'high', 'low', 'close', 'volume']]
            
            # 确保数据类型正确
            for col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 删除缺失值
            df.dropna(inplace=True)
            
            logger.info(f"成功获取 {stock_code} 数据: {len(df)} 条记录")
            return df
            
        except Exception as e:
            logger.error(f"获取股票数据失败: {e}")
            return None
    
    def run_backtest(self, stock_code, stock_name=None, start_date=None, end_date=None, initial_cash=100000.0):
        """
        运行回测
        
        Args:
            stock_code: 股票代码（必填）
            stock_name: 股票名称（选填，如果为空则自动获取）
            start_date: 开始日期 "YYYY-MM-DD"
            end_date: 结束日期 "YYYY-MM-DD"
            initial_cash: 初始资金
            
        Returns:
            dict: 回测结果
        """
        try:
            # 1. 如果没有提供股票名称，自动获取
            if not stock_name or stock_name.strip() == '':
                logger.info(f"未提供股票名称，正在自动获取...")
                stock_name = self.get_stock_name(stock_code)
            
            # 2. 获取数据
            logger.info(f"开始回测: {stock_name}({stock_code}), 周期: {start_date} ~ {end_date}")
            df = self.get_stock_data(stock_code, start_date, end_date)
            
            if df is None or len(df) < 150:  # 至少需要150天数据（120日均线+缓冲）
                return {
                    'success': False,
                    'message': '数据不足，至少需要150个交易日数据'
                }
            
            # 3. 检查热门概念趋势（使用回测结束日期）
            hot_trend_info = self.check_hot_concept_trend(stock_code, end_date)
            logger.info(
                f"热门趋势分析: 板块={hot_trend_info['board_name']}, "
                f"近两周前5次数={hot_trend_info['top5_count']}, "
                f"得分={hot_trend_info['score']}"
            )
            
            # 4. 创建Cerebro引擎
            cerebro = bt.Cerebro()
            
            # 5. 添加策略
            cerebro.addstrategy(TideLawStrategy)
            
            # 6. 加载数据
            data = bt.feeds.PandasData(dataname=df)
            cerebro.adddata(data)
            
            # 7. 设置初始资金
            cerebro.broker.setcash(initial_cash)
            
            # 8. 设置手续费（万分之三 + 印花税千分之一）
            # 买入：0.0003，卖出：0.0003 + 0.001 = 0.0013
            cerebro.broker.setcommission(commission=0.0003)
            
            # 9. 设置每次买入的股数（这里简化为固定资金占比）
            # 例如：每次用30%的资金买入
            cerebro.addsizer(bt.sizers.PercentSizer, percents=30)
            
            # 10. 添加分析器
            cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe', timeframe=bt.TimeFrame.Days, riskfreerate=0.03)
            cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
            cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
            cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
            
            # 11. 记录初始资金
            start_value = cerebro.broker.getvalue()
            logger.info(f'初始资金: {start_value:.2f}')
            
            # 12. 运行回测
            results = cerebro.run()
            strat = results[0]
            
            # 13. 记录最终资金
            end_value = cerebro.broker.getvalue()
            
            # 防止除零错误
            if start_value == 0:
                total_return = 0.0
            else:
                total_return = ((end_value - start_value) / start_value) * 100
            
            logger.info(f'期末资金: {end_value:.2f}')
            logger.info(f'总收益率: {total_return:.2f}%')
            
            # 12. 提取分析结果
            sharpe_ratio = strat.analyzers.sharpe.get_analysis().get('sharperatio', None)
            drawdown = strat.analyzers.drawdown.get_analysis()
            returns = strat.analyzers.returns.get_analysis()
            trades = strat.analyzers.trades.get_analysis()
            
            # 安全获取交易统计数据
            total_trades_closed = trades.get('total', {}).get('closed', 0)
            total_won = trades.get('won', {}).get('total', 0)
            total_lost = trades.get('lost', {}).get('total', 0)
            
            # 计算胜率（防止除零）
            if total_trades_closed > 0:
                win_rate = (total_won / total_trades_closed) * 100
            else:
                win_rate = 0.0
            
            # 13. 构建返回结果
            result = {
                'success': True,
                'stock_code': stock_code,
                'stock_name': stock_name,
                'start_date': start_date,
                'end_date': end_date,
                'initial_cash': start_value,
                'final_value': end_value,
                'total_return': total_return,
                'sharpe_ratio': sharpe_ratio if sharpe_ratio else 0.0,
                'max_drawdown': abs(drawdown.get('max', {}).get('drawdown', 0.0)),
                'max_drawdown_period': drawdown.get('max', {}).get('len', 0),
                'total_trades': total_trades_closed,
                'win_trades': total_won,
                'lose_trades': total_lost,
                'win_rate': win_rate,
                'trades_log': strat.trades_log,  # 交易明细
                # 热门趋势分析
                'hot_trend': hot_trend_info
            }
            
            # 14. 保存到数据库
            self.save_backtest_result(result)
            
            return result
            
        except Exception as e:
            logger.error(f"回测失败: {e}", exc_info=True)
            return {
                'success': False,
                'message': f'回测失败: {str(e)}'
            }
    
    def save_backtest_result(self, result):
        """保存回测结果到数据库"""
        try:
            backtest_result = StockBacktestResult(
                stock_code=result['stock_code'],
                stock_name=result['stock_name'],
                start_date=result['start_date'],
                end_date=result['end_date'],
                initial_cash=result['initial_cash'],
                final_value=result['final_value'],
                total_return=result['total_return'],
                sharpe_ratio=result['sharpe_ratio'],
                max_drawdown=result['max_drawdown'],
                max_drawdown_period=result['max_drawdown_period'],
                total_trades=result['total_trades'],
                win_trades=result['win_trades'],
                lose_trades=result['lose_trades'],
                win_rate=result['win_rate']
            )
            
            self.db.add(backtest_result)
            self.db.commit()
            
            logger.info(f"回测结果已保存到数据库: {result['stock_name']}({result['stock_code']})")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"保存回测结果失败: {e}")
    
    def get_backtest_history(self, stock_code=None):
        """获取历史回测记录"""
        try:
            query = self.db.query(StockBacktestResult).order_by(
                StockBacktestResult.created_at.desc()
            )
            
            if stock_code:
                query = query.filter(StockBacktestResult.stock_code == stock_code)
            
            results = query.limit(50).all()
            
            return [{
                'id': r.id,
                'stock_code': r.stock_code,
                'stock_name': r.stock_name,
                'start_date': r.start_date,
                'end_date': r.end_date,
                'total_return': r.total_return,
                'sharpe_ratio': r.sharpe_ratio,
                'max_drawdown': r.max_drawdown,
                'win_rate': r.win_rate,
                'total_trades': r.total_trades,
                'created_at': r.created_at.strftime('%Y-%m-%d %H:%M:%S')
            } for r in results]
            
        except Exception as e:
            logger.error(f"获取回测历史失败: {e}")
            return []
    
    def __del__(self):
        """析构函数"""
        if hasattr(self, 'db'):
            self.db.close()

