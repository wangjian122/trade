"""
威科夫技术分析服务
基于用户交易纪要的分析方法实现
"""
import akshare as ak
import pandas as pd
import json
from datetime import datetime, timedelta
from database import get_db, StockAnalysisResult, ConceptBoard, ConceptStock
from sqlalchemy import and_
from data_service import DataService


class WyckoffAnalysisService:
    """威科夫分析服务"""
    
    @staticmethod
    def get_stock_basic_info(stock_code):
        """
        获取股票基本信息
        Returns:
            dict: {stock_name, stock_code}
        """
        try:
            # 去除股票代码的前缀(如 sh, sz)
            clean_code = stock_code.replace('sh', '').replace('sz', '').replace('SH', '').replace('SZ', '')
            
            # 获取股票信息
            df = ak.stock_individual_info_em(symbol=clean_code)
            if df is not None and not df.empty:
                stock_name = df[df['item'] == '股票简称']['value'].values
                if len(stock_name) > 0:
                    return {
                        'stock_code': clean_code,
                        'stock_name': stock_name[0]
                    }
            
            return {'stock_code': clean_code, 'stock_name': '未知'}
        except Exception as e:
            print(f"获取股票基本信息失败: {e}")
            return {'stock_code': stock_code, 'stock_name': '未知'}
    
    @staticmethod
    def check_hot_concept(stock_code, trade_date):
        """
        检查股票是否属于热门概念（双重判断）
        
        判断逻辑（满足任意一个即为热门）：
        1. 当天判断：该板块今天是否在前10名（捕捉爆发性热点）
        2. 趋势判断：该板块近两周是否经常进入前5（>=3次）（捕捉持续热点）
        
        Args:
            stock_code: 股票代码
            trade_date: 交易日期
        Returns:
            dict: {
                is_hot: bool,           # 是否热门（满足任意条件）
                concepts: [板块名称],    # 所属板块列表
                ranks: [排名],          # 当天排名（如果在前10）
                top5_count: int,        # 近两周前5次数
                hot_reason: str         # 热门原因（今天/趋势/双重）
            }
        """
        db = get_db()
        try:
            from datetime import datetime, timedelta
            
            # 1. 获取股票所属板块
            # 方式1: 从数据库查询
            stock_info = db.query(ConceptStock).filter(
                ConceptStock.stock_code == stock_code
            ).first()
            
            board_name = None
            if stock_info:
                board_name = stock_info.board_name
            
            # 方式2: 如果数据库没有，从AkShare获取
            if not board_name:
                board_name = WyckoffAnalysisService.get_stock_board(stock_code)
            
            if not board_name:
                return {
                    'is_hot': False,
                    'concepts': [],
                    'ranks': [],
                    'top5_count': 0,
                    'hot_reason': '未找到所属板块'
                }
            
            # 2. 判断条件A：当天是否在前10名（爆发性热点）
            board_today = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.board_name == board_name,
                    ConceptBoard.date == trade_date,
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
            if isinstance(trade_date, str):
                end_date = datetime.strptime(trade_date, '%Y-%m-%d')
            else:
                end_date = trade_date
            
            start_date = end_date - timedelta(days=14)
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            # 查询该板块近两周的排名数据（只统计前5名）
            top5_count = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.board_name == board_name,
                    ConceptBoard.date >= start_date_str,
                    ConceptBoard.date <= end_date_str,
                    ConceptBoard.rank <= 5,
                    ConceptBoard.is_deleted == False
                )
            ).count()
            
            is_hot_trend = top5_count >= 3
            
            # 4. 综合判断（满足任意一个即为热门）
            is_hot = is_hot_today or is_hot_trend
            
            # 5. 确定热门原因
            if is_hot_today and is_hot_trend:
                hot_reason = '🔥🔥 今天热门 + 持续热门'
            elif is_hot_today:
                hot_reason = '🔥 今天排名前10（爆发性热点）'
            elif is_hot_trend:
                hot_reason = '📈 近两周经常前5（持续热点）'
            else:
                hot_reason = '普通板块'
            
            return {
                'is_hot': is_hot,
                'concepts': [board_name] if board_name else [],
                'ranks': [current_rank] if current_rank else [],
                'top5_count': top5_count,
                'hot_reason': hot_reason
            }
            
        except Exception as e:
            print(f"检查热门概念失败: {e}")
            return {
                'is_hot': False,
                'concepts': [],
                'ranks': [],
                'top5_count': 0,
                'hot_reason': f'检查失败: {str(e)}'
            }
        finally:
            db.close()
    
    @staticmethod
    def get_stock_board(stock_code):
        """
        获取股票所属板块
        Returns:
            str: 板块名称
        """
        try:
            # 使用 akshare 获取个股所属概念
            df = ak.stock_individual_info_em(symbol=stock_code)
            if df is not None and not df.empty:
                # 查找所属概念
                concept_row = df[df['item'] == '所属概念']
                if not concept_row.empty:
                    concepts = concept_row['value'].values[0]
                    # 取第一个概念作为主板块
                    if concepts and '，' in concepts:
                        return concepts.split('，')[0]
                    return concepts if concepts else None
            return None
        except Exception as e:
            print(f"获取股票板块失败: {e}")
            return None
    
    @staticmethod
    def get_kline_data(stock_code, period='daily', adjust='qfq'):
        """
        获取K线数据
        Args:
            stock_code: 股票代码
            period: 周期 'daily'(日线) 'weekly'(周线)
            adjust: 复权类型 'qfq'(前复权)
        Returns:
            DataFrame
        """
        try:
            if period == 'weekly':
                df = ak.stock_zh_a_hist(symbol=stock_code, period="weekly", adjust=adjust)
            elif period == '15min':
                # 15分钟K线
                df = ak.stock_zh_a_hist_min_em(symbol=stock_code, period='15', adjust=adjust)
            else:
                df = ak.stock_zh_a_hist(symbol=stock_code, period="daily", adjust=adjust)
            
            if df is not None and not df.empty:
                return df
            return None
        except Exception as e:
            print(f"获取K线数据失败 ({period}): {e}")
            return None
    
    @staticmethod
    def analyze_wyckoff_law(df, recent_days=5):
        """
        分析威科夫三大定律: 成交量上涨 + 涨幅上涨
        Args:
            df: K线数据 (DataFrame), 需要包含: 日期, 成交量, 涨跌幅
            recent_days: 分析最近N个周期
        Returns:
            dict: {
                volume_increase: bool,  # 成交量是否递增
                price_increase: bool,   # 涨幅是否递增
                wyckoff_pass: bool,     # 是否符合威科夫定律
                reason: str,            # 分析原因
                data: []                # 详细数据
            }
        """
        if df is None or df.empty or len(df) < recent_days:
            return {
                'volume_increase': False,
                'price_increase': False,
                'wyckoff_pass': False,
                'reason': '数据不足',
                'data': []
            }
        
        # 取最近N个周期
        recent_df = df.tail(recent_days).copy()
        
        # 确保列名正确
        if '成交量' not in recent_df.columns:
            recent_df['成交量'] = recent_df.get('volume', recent_df.get('vol', 0))
        if '涨跌幅' not in recent_df.columns:
            recent_df['涨跌幅'] = recent_df.get('change', recent_df.get('pct_chg', 0))
        
        volumes = recent_df['成交量'].tolist()
        changes = recent_df['涨跌幅'].tolist()
        dates = recent_df['日期'].tolist() if '日期' in recent_df.columns else recent_df.index.tolist()
        
        # 判断成交量趋势 (允许1-2次小幅回调)
        volume_increase_count = 0
        for i in range(1, len(volumes)):
            if volumes[i] > volumes[i-1]:
                volume_increase_count += 1
        volume_increase = volume_increase_count >= (len(volumes) - 2)  # 至少N-1次上涨
        
        # 判断涨幅趋势 (整体向上)
        price_sum = sum([c for c in changes if c > 0])
        price_increase = price_sum > 0 and changes[-1] > -2  # 最近一次不能大跌
        
        # 威科夫定律: 成交量上涨 + 涨幅上涨
        wyckoff_pass = volume_increase and price_increase
        
        # 生成分析原因
        reason_parts = []
        if volume_increase:
            reason_parts.append(f"成交量递增({volume_increase_count}/{len(volumes)-1}次)")
        else:
            reason_parts.append(f"成交量未递增({volume_increase_count}/{len(volumes)-1}次)")
        
        if price_increase:
            reason_parts.append(f"涨幅向上(累计+{price_sum:.2f}%)")
        else:
            reason_parts.append(f"涨幅不足(累计{price_sum:.2f}%)")
        
        reason = "; ".join(reason_parts)
        
        # 详细数据
        data = [
            {
                'date': str(dates[i]),
                'volume': float(volumes[i]),
                'change': float(changes[i])
            }
            for i in range(len(dates))
        ]
        
        return {
            'volume_increase': volume_increase,
            'price_increase': price_increase,
            'wyckoff_pass': wyckoff_pass,
            'reason': reason,
            'data': data
        }
    
    @staticmethod
    def find_benchmark_volume(df, days=30, ratio=1.5):
        """
        寻找标杆量能: 近N个交易日中，成交量 > 平均成交量 * ratio 的最大量
        Args:
            df: 日线数据
            days: 分析天数 (默认30天)
            ratio: 倍数 (默认1.5倍)
        Returns:
            dict: {
                has_benchmark: bool,
                date: str,
                volume: float,
                ratio: float,
                avg_volume: float
            }
        """
        if df is None or df.empty or len(df) < days:
            return {'has_benchmark': False, 'date': None, 'volume': 0, 'ratio': 0, 'avg_volume': 0}
        
        recent_df = df.tail(days).copy()
        
        if '成交量' not in recent_df.columns:
            recent_df['成交量'] = recent_df.get('volume', recent_df.get('vol', 0))
        
        avg_volume = recent_df['成交量'].mean()
        benchmark_volume = avg_volume * ratio
        
        # 找到成交量 >= 标杆量能的记录
        benchmarks = recent_df[recent_df['成交量'] >= benchmark_volume]
        
        if not benchmarks.empty:
            # 取最大的一个
            max_idx = benchmarks['成交量'].idxmax()
            max_row = benchmarks.loc[max_idx]
            
            return {
                'has_benchmark': True,
                'date': str(max_row.get('日期', max_idx)),
                'volume': float(max_row['成交量']),
                'ratio': float(max_row['成交量'] / avg_volume),
                'avg_volume': float(avg_volume)
            }
        
        return {'has_benchmark': False, 'date': None, 'volume': 0, 'ratio': 0, 'avg_volume': float(avg_volume)}
    
    @staticmethod
    def analyze_week_trend(stock_code, recent_weeks=5):
        """
        分析周线趋势
        Args:
            stock_code: 股票代码
            recent_weeks: 分析最近N周
        Returns:
            dict: 周线分析结果
        """
        df = WyckoffAnalysisService.get_kline_data(stock_code, period='weekly')
        
        if df is None or df.empty:
            return {
                'pass': False,
                'reason': '无法获取周线数据',
                'volume_increase': False,
                'price_increase': False,
                'wyckoff_pass': False,
                'data': []
            }
        
        # 威科夫分析
        result = WyckoffAnalysisService.analyze_wyckoff_law(df, recent_days=recent_weeks)
        
        return {
            'pass': result['wyckoff_pass'],
            'reason': result['reason'],
            'volume_increase': result['volume_increase'],
            'price_increase': result['price_increase'],
            'wyckoff_pass': result['wyckoff_pass'],
            'data': result['data']
        }
    
    @staticmethod
    def analyze_day_trend(stock_code, recent_days=15, benchmark_days=30):
        """
        分析日线趋势
        逻辑:
        1. 近3周(~15天)需要出现标杆量能 (成交量 > 30日均量 * 1.5)
        2. 标杆量能后,符合威科夫三大定律
        """
        df = WyckoffAnalysisService.get_kline_data(stock_code, period='daily')
        
        if df is None or df.empty:
            return {
                'pass': False,
                'reason': '无法获取日线数据',
                'has_benchmark': False,
                'benchmark_info': {},
                'volume_increase': False,
                'price_increase': False,
                'wyckoff_pass': False,
                'data': []
            }
        
        # 1. 查找标杆量能
        benchmark = WyckoffAnalysisService.find_benchmark_volume(df, days=benchmark_days, ratio=1.5)
        
        if not benchmark['has_benchmark']:
            return {
                'pass': False,
                'reason': f'近{benchmark_days}日未出现标杆量能(>30日均量1.5倍)',
                'has_benchmark': False,
                'benchmark_info': benchmark,
                'volume_increase': False,
                'price_increase': False,
                'wyckoff_pass': False,
                'data': []
            }
        
        # 2. 标杆量能后的威科夫分析
        recent_df = df.tail(recent_days)
        wyckoff_result = WyckoffAnalysisService.analyze_wyckoff_law(recent_df, recent_days=min(10, len(recent_df)))
        
        passed = benchmark['has_benchmark'] and wyckoff_result['wyckoff_pass']
        
        reason_parts = [
            f"标杆量能: {benchmark['date']} ({benchmark['ratio']:.2f}倍)",
            wyckoff_result['reason']
        ]
        
        return {
            'pass': passed,
            'reason': "; ".join(reason_parts),
            'has_benchmark': benchmark['has_benchmark'],
            'benchmark_info': benchmark,
            'volume_increase': wyckoff_result['volume_increase'],
            'price_increase': wyckoff_result['price_increase'],
            'wyckoff_pass': wyckoff_result['wyckoff_pass'],
            'data': wyckoff_result['data']
        }
    
    @staticmethod
    def analyze_15min_tide(stock_code, compare_days=5):
        """
        分析15分钟K线潮汐
        逻辑: 当天15分钟最大成交量 vs 之前N天的量能, 符合威科夫定律
        """
        try:
            df = WyckoffAnalysisService.get_kline_data(stock_code, period='15min')
            
            if df is None or df.empty:
                return {
                    'pass': False,
                    'reason': '无法获取15分钟K线数据',
                    'max_volume': 0,
                    'max_time': None,
                    'volume_increase': False,
                    'price_increase': False,
                    'wyckoff_pass': False,
                    'data': []
                }
            
            # 确保有日期列
            if '时间' in df.columns:
                df['日期'] = pd.to_datetime(df['时间'])
            elif 'datetime' in df.columns:
                df['日期'] = pd.to_datetime(df['datetime'])
            else:
                df['日期'] = df.index
            
            # 按日期分组
            df['date_only'] = df['日期'].dt.date
            grouped = df.groupby('date_only')
            
            if len(grouped) < 2:
                return {
                    'pass': False,
                    'reason': '15分钟数据不足',
                    'max_volume': 0,
                    'max_time': None,
                    'volume_increase': False,
                    'price_increase': False,
                    'wyckoff_pass': False,
                    'data': []
                }
            
            # 获取每天的最大成交量
            daily_max_volumes = []
            for date, group in grouped:
                if '成交量' not in group.columns:
                    group['成交量'] = group.get('volume', group.get('vol', 0))
                
                max_vol_idx = group['成交量'].idxmax()
                max_vol_row = group.loc[max_vol_idx]
                
                daily_max_volumes.append({
                    'date': str(date),
                    'volume': float(max_vol_row['成交量']),
                    'time': str(max_vol_row['日期']),
                    'change': float(max_vol_row.get('涨跌幅', max_vol_row.get('change', 0)))
                })
            
            # 取最近N+1天 (最后一天是今天)
            recent_data = daily_max_volumes[-(compare_days+1):]
            
            if len(recent_data) < 2:
                return {
                    'pass': False,
                    'reason': '潮汐数据不足',
                    'max_volume': 0,
                    'max_time': None,
                    'volume_increase': False,
                    'price_increase': False,
                    'wyckoff_pass': False,
                    'data': recent_data
                }
            
            # 构造DataFrame用于威科夫分析
            tide_df = pd.DataFrame(recent_data)
            tide_df.rename(columns={'volume': '成交量', 'change': '涨跌幅', 'date': '日期'}, inplace=True)
            
            # 威科夫分析
            wyckoff_result = WyckoffAnalysisService.analyze_wyckoff_law(tide_df, recent_days=len(tide_df))
            
            # 今天的最大量
            today_data = recent_data[-1]
            
            return {
                'pass': wyckoff_result['wyckoff_pass'],
                'reason': wyckoff_result['reason'],
                'max_volume': today_data['volume'],
                'max_time': today_data['time'],
                'volume_increase': wyckoff_result['volume_increase'],
                'price_increase': wyckoff_result['price_increase'],
                'wyckoff_pass': wyckoff_result['wyckoff_pass'],
                'data': recent_data
            }
            
        except Exception as e:
            print(f"分析15分钟潮汐失败: {e}")
            return {
                'pass': False,
                'reason': f'分析失败: {str(e)}',
                'max_volume': 0,
                'max_time': None,
                'volume_increase': False,
                'price_increase': False,
                'wyckoff_pass': False,
                'data': []
            }
    
    @staticmethod
    def calculate_score(hot_concept_info, board_name, week_result, day_result, tide_result):
        """
        计算综合评分
        评分逻辑:
        - 热门概念: 20分
        - 所属板块: 10分
        - 周线趋势: 20分
        - 日线趋势: 25分 (标杆量能15分 + 威科夫10分)
        - 潮汐分析: 15分
        - 个股分析: 10分 (已包含在上述分析中)
        """
        score = 0
        
        # 热门概念
        if hot_concept_info['is_hot']:
            score += 20
        
        # 所属板块
        if board_name:
            score += 10
        
        # 周线趋势
        if week_result['pass']:
            score += 20
        elif week_result['volume_increase'] or week_result['price_increase']:
            score += 10  # 部分通过
        
        # 日线趋势
        if day_result['has_benchmark']:
            score += 15
        if day_result['wyckoff_pass']:
            score += 10
        
        # 潮汐分析
        if tide_result['pass']:
            score += 15
        elif tide_result['volume_increase'] or tide_result['price_increase']:
            score += 8  # 部分通过
        
        return min(score, 100)
    
    @staticmethod
    def generate_summary_and_advice(stock_info, hot_concept_info, board_name, week_result, day_result, tide_result, score):
        """生成分析总结和操作建议"""
        summary_parts = []
        advice_parts = []
        
        # 股票基本信息
        summary_parts.append(f"【{stock_info['stock_name']}({stock_info['stock_code']})】")
        
        # 热门概念
        if hot_concept_info['is_hot']:
            concepts_str = "、".join([f"{c}(第{r}名)" for c, r in zip(hot_concept_info['concepts'], hot_concept_info['ranks'])])
            summary_parts.append(f"✅ 属于热门概念: {concepts_str}")
            advice_parts.append("✅ 符合热点板块轮动策略")
        else:
            summary_parts.append("❌ 非热门概念股")
            advice_parts.append("⚠️ 非热门板块,关注度可能不足")
        
        # 板块信息
        if board_name:
            summary_parts.append(f"📊 所属板块: {board_name}")
        
        # 周线趋势
        if week_result['pass']:
            summary_parts.append(f"✅ 周线趋势: 通过 ({week_result['reason']})")
        else:
            summary_parts.append(f"❌ 周线趋势: 不通过 ({week_result['reason']})")
            advice_parts.append("⚠️ 周线趋势较弱,建议等待确认")
        
        # 日线趋势
        if day_result['pass']:
            summary_parts.append(f"✅ 日线趋势: 通过 ({day_result['reason']})")
        else:
            summary_parts.append(f"❌ 日线趋势: 不通过 ({day_result['reason']})")
            if not day_result['has_benchmark']:
                advice_parts.append("⚠️ 缺少标杆量能,多头力量不足")
        
        # 潮汐分析
        if tide_result['pass']:
            summary_parts.append(f"✅ 潮汐分析: 通过 ({tide_result['reason']})")
            advice_parts.append("✅ 潮汐量能强势,符合买入时机")
        else:
            summary_parts.append(f"❌ 潮汐分析: 不通过 ({tide_result['reason']})")
            advice_parts.append("⚠️ 潮汐量能减弱,等待新的多头入场")
        
        # 综合评分
        summary_parts.append(f"\n📈 综合评分: {score}/100")
        
        # 操作建议
        if score >= 80:
            advice_parts.insert(0, "🟢 强烈推荐: 符合威科夫定律,可重点关注")
        elif score >= 60:
            advice_parts.insert(0, "🟡 谨慎关注: 部分指标通过,建议等待更好时机")
        else:
            advice_parts.insert(0, "🔴 暂不推荐: 多数指标未通过,不符合买入条件")
        
        summary = "\n".join(summary_parts)
        advice = "\n".join(advice_parts)
        
        return summary, advice
    
    @staticmethod
    def analyze_stock(stock_code, trade_date=None):
        """
        完整分析一只股票
        Args:
            stock_code: 股票代码
            trade_date: 分析日期 (默认最新交易日)
        Returns:
            dict: 完整分析结果
        """
        if not trade_date:
            trade_date = DataService.get_latest_trade_date()
        
        print(f"\n{'='*60}")
        print(f"开始分析股票: {stock_code} (日期: {trade_date})")
        print(f"{'='*60}")
        
        # 1. 获取股票基本信息
        print("📊 获取股票基本信息...")
        stock_info = WyckoffAnalysisService.get_stock_basic_info(stock_code)
        
        # 2. 检查是否热门概念
        print("🔥 检查是否热门概念...")
        hot_concept_info = WyckoffAnalysisService.check_hot_concept(stock_code, trade_date)
        
        # 3. 获取所属板块
        print("📋 获取所属板块...")
        board_name = WyckoffAnalysisService.get_stock_board(stock_code)
        
        # 4. 周线趋势分析
        print("📈 分析周线趋势...")
        week_result = WyckoffAnalysisService.analyze_week_trend(stock_code, recent_weeks=5)
        
        # 5. 日线趋势分析
        print("📊 分析日线趋势...")
        day_result = WyckoffAnalysisService.analyze_day_trend(stock_code, recent_days=15, benchmark_days=30)
        
        # 6. 15分钟潮汐分析
        print("🌊 分析15分钟潮汐...")
        tide_result = WyckoffAnalysisService.analyze_15min_tide(stock_code, compare_days=5)
        
        # 7. 计算综合评分
        print("💯 计算综合评分...")
        score = WyckoffAnalysisService.calculate_score(
            hot_concept_info, board_name, week_result, day_result, tide_result
        )
        
        # 8. 生成总结和建议
        print("📝 生成分析报告...")
        summary, advice = WyckoffAnalysisService.generate_summary_and_advice(
            stock_info, hot_concept_info, board_name, week_result, day_result, tide_result, score
        )
        
        # 9. 判断通过状态
        if score >= 80:
            pass_status = 'passed'
        elif score >= 60:
            pass_status = 'warning'
        else:
            pass_status = 'failed'
        
        # 10. 保存到数据库
        print("💾 保存分析结果...")
        db = get_db()
        try:
            # 检查是否已存在
            existing = db.query(StockAnalysisResult).filter(
                and_(
                    StockAnalysisResult.stock_code == stock_code,
                    StockAnalysisResult.analysis_date == trade_date
                )
            ).first()
            
            detail_data = json.dumps({
                'week': week_result,
                'day': day_result,
                'tide': tide_result
            }, ensure_ascii=False)
            
            if existing:
                # 更新
                existing.stock_name = stock_info['stock_name']
                existing.is_hot_concept = hot_concept_info['is_hot']
                existing.hot_concepts = ",".join(hot_concept_info['concepts'])
                existing.hot_concept_top5_count = hot_concept_info.get('top5_count', 0)
                existing.hot_concept_ranks = ",".join([str(r) for r in hot_concept_info['ranks']])
                existing.hot_concept_reason = hot_concept_info.get('hot_reason', '')
                existing.board_name = board_name
                existing.board_rank = hot_concept_info['ranks'][0] if hot_concept_info['ranks'] else None
                existing.week_trend_pass = week_result['pass']
                existing.week_trend_reason = week_result['reason']
                existing.week_volume_increase = week_result['volume_increase']
                existing.week_price_increase = week_result['price_increase']
                existing.week_wyckoff_pass = week_result['wyckoff_pass']
                existing.day_trend_pass = day_result['pass']
                existing.day_trend_reason = day_result['reason']
                existing.day_has_benchmark_volume = day_result['has_benchmark']
                existing.day_benchmark_date = day_result['benchmark_info'].get('date')
                existing.day_benchmark_ratio = day_result['benchmark_info'].get('ratio')
                existing.day_volume_increase = day_result['volume_increase']
                existing.day_price_increase = day_result['price_increase']
                existing.day_wyckoff_pass = day_result['wyckoff_pass']
                existing.tide_pass = tide_result['pass']
                existing.tide_reason = tide_result['reason']
                existing.tide_max_volume = tide_result['max_volume']
                existing.tide_max_time = tide_result['max_time']
                existing.tide_volume_increase = tide_result['volume_increase']
                existing.tide_price_increase = tide_result['price_increase']
                existing.tide_wyckoff_pass = tide_result['wyckoff_pass']
                existing.stock_week_pass = week_result['pass']
                existing.stock_day_pass = day_result['pass']
                existing.stock_tide_pass = tide_result['pass']
                existing.total_score = score
                existing.pass_status = pass_status
                existing.summary = summary
                existing.advice = advice
                existing.detail_data = detail_data
                existing.updated_at = datetime.now()
            else:
                # 新增
                result = StockAnalysisResult(
                    stock_code=stock_code,
                    stock_name=stock_info['stock_name'],
                    analysis_date=trade_date,
                    is_hot_concept=hot_concept_info['is_hot'],
                    hot_concepts=",".join(hot_concept_info['concepts']),
                    hot_concept_top5_count=hot_concept_info.get('top5_count', 0),
                    hot_concept_ranks=",".join([str(r) for r in hot_concept_info['ranks']]),
                    hot_concept_reason=hot_concept_info.get('hot_reason', ''),
                    board_name=board_name,
                    board_rank=hot_concept_info['ranks'][0] if hot_concept_info['ranks'] else None,
                    week_trend_pass=week_result['pass'],
                    week_trend_reason=week_result['reason'],
                    week_volume_increase=week_result['volume_increase'],
                    week_price_increase=week_result['price_increase'],
                    week_wyckoff_pass=week_result['wyckoff_pass'],
                    day_trend_pass=day_result['pass'],
                    day_trend_reason=day_result['reason'],
                    day_has_benchmark_volume=day_result['has_benchmark'],
                    day_benchmark_date=day_result['benchmark_info'].get('date'),
                    day_benchmark_ratio=day_result['benchmark_info'].get('ratio'),
                    day_volume_increase=day_result['volume_increase'],
                    day_price_increase=day_result['price_increase'],
                    day_wyckoff_pass=day_result['wyckoff_pass'],
                    tide_pass=tide_result['pass'],
                    tide_reason=tide_result['reason'],
                    tide_max_volume=tide_result['max_volume'],
                    tide_max_time=tide_result['max_time'],
                    tide_volume_increase=tide_result['volume_increase'],
                    tide_price_increase=tide_result['price_increase'],
                    tide_wyckoff_pass=tide_result['wyckoff_pass'],
                    stock_week_pass=week_result['pass'],
                    stock_day_pass=day_result['pass'],
                    stock_tide_pass=tide_result['pass'],
                    total_score=score,
                    pass_status=pass_status,
                    summary=summary,
                    advice=advice,
                    detail_data=detail_data
                )
                db.add(result)
            
            db.commit()
            print("✅ 分析完成并已保存!")
            
            # 返回结果
            result_dict = existing.to_dict() if existing else result.to_dict()
            print(f"\n{'='*60}")
            print("📊 分析结果:")
            print(f"{'='*60}")
            print(summary)
            print(f"\n{'='*60}")
            print("💡 操作建议:")
            print(f"{'='*60}")
            print(advice)
            print(f"{'='*60}\n")
            
            return result_dict
            
        except Exception as e:
            db.rollback()
            print(f"❌ 保存失败: {e}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def analyze_multiple_stocks(stock_codes, trade_date=None):
        """
        批量分析多只股票
        Args:
            stock_codes: 股票代码列表
            trade_date: 分析日期
        Returns:
            list: 分析结果列表
        """
        results = []
        total = len(stock_codes)
        
        for idx, stock_code in enumerate(stock_codes, 1):
            print(f"\n进度: {idx}/{total}")
            try:
                result = WyckoffAnalysisService.analyze_stock(stock_code, trade_date)
                results.append(result)
            except Exception as e:
                print(f"❌ 分析{stock_code}失败: {e}")
                results.append({
                    'stock_code': stock_code,
                    'error': str(e),
                    'pass_status': 'failed'
                })
        
        return results

