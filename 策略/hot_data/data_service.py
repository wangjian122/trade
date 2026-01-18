"""
数据服务层 - 负责获取和存储数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import and_, desc
from database import get_db, ConceptBoard, ConceptStock, TradingCalendar


class DataService:
    
    @staticmethod
    def sync_trading_calendar(years=3):
        """
        同步交易日历到数据库
        Args:
            years: 同步最近N年的数据，默认3年
        Returns:
            dict: 同步结果
        """
        db = get_db()
        try:
            print(f"开始同步交易日历（最近{years}年）...")
            
            # 从 akshare 获取交易日历
            df = ak.tool_trade_date_hist_sina()
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')
            
            # 只保留最近N年的数据
            start_date = (datetime.now() - timedelta(days=365*years)).strftime('%Y-%m-%d')
            df = df[df['trade_date'] >= start_date]
            
            # 清空旧数据
            db.query(TradingCalendar).delete()
            
            # 批量插入
            count = 0
            for _, row in df.iterrows():
                calendar = TradingCalendar(
                    trade_date=row['trade_date'],
                    is_trading_day=True
                )
                db.add(calendar)
                count += 1
            
            db.commit()
            
            # 获取日期范围
            min_date = df['trade_date'].min()
            max_date = df['trade_date'].max()
            
            print(f"✅ 交易日历同步完成！共 {count} 条记录")
            print(f"日期范围: {min_date} ~ {max_date}")
            
            return {
                'success': True,
                'message': f'同步成功！共 {count} 条交易日',
                'count': count,
                'min_date': min_date,
                'max_date': max_date
            }
            
        except Exception as e:
            db.rollback()
            print(f"同步交易日历失败: {e}")
            return {
                'success': False,
                'message': f'同步失败: {str(e)}',
                'count': 0
            }
        finally:
            db.close()
    
    @staticmethod
    def get_latest_trade_date():
        """
        获取最近的交易日期
        优先从数据库查询，如果没有则调用接口并缓存
        """
        db = get_db()
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            
            # 先从数据库查询
            latest_trade = db.query(TradingCalendar).filter(
                and_(
                    TradingCalendar.trade_date <= today,
                    TradingCalendar.is_trading_day == True
                )
            ).order_by(desc(TradingCalendar.trade_date)).first()
            
            if latest_trade:
                # 找到了，直接返回
                print(f"📅 使用缓存交易日: {latest_trade.trade_date}")
                return latest_trade.trade_date
            
            # 数据库没有数据，从接口获取
            print("⚠️ 交易日历未初始化，正在从接口获取...")
            
            try:
                df = ak.tool_trade_date_hist_sina()
                df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y%m%d')
                
                trade_dates = sorted(df['trade_date'].tolist(), reverse=True)
                today_str = datetime.now().strftime('%Y%m%d')
                
                for trade_date in trade_dates:
                    if trade_date <= today_str:
                        result = datetime.strptime(trade_date, '%Y%m%d').strftime('%Y-%m-%d')
                        print(f"📅 从接口获取交易日: {result}")
                        print("💡 提示: 建议同步交易日历到数据库以提高性能")
                        return result
                
                return today
                
            except Exception as e:
                print(f"⚠️ 接口获取失败，使用简单判断: {e}")
                # 降级方案：周末判断
                today_obj = datetime.now()
                weekday = today_obj.weekday()
                
                if weekday == 5:  # 周六
                    return (today_obj - timedelta(days=1)).strftime('%Y-%m-%d')
                elif weekday == 6:  # 周日
                    return (today_obj - timedelta(days=2)).strftime('%Y-%m-%d')
                else:
                    return today
                    
        finally:
            db.close()
    
    @staticmethod
    def get_hot_concepts(top_n=10, force_refresh=False):
        """
        获取热门概念板块（按涨跌幅排序）
        Args:
            top_n: 获取前N个
            force_refresh: 是否强制刷新
        """
        trade_date = DataService.get_latest_trade_date()  # 使用交易日期
        db = get_db()
        
        try:
            # 先查询数据库
            if not force_refresh:
                db_data = db.query(ConceptBoard).filter(
                    and_(
                        ConceptBoard.date == trade_date,
                        ConceptBoard.is_deleted == False
                    )
                ).order_by(ConceptBoard.rank).all()
                
                # 如果数据库中有数据且数量匹配，直接返回
                if len(db_data) == top_n:
                    print(f"使用缓存数据（交易日: {trade_date}）")
                    return [item.to_dict() for item in db_data]
            
            # 否则从接口获取最新数据
            print(f"从接口获取热门概念板块数据（交易日: {trade_date}）...")
            df = ak.stock_board_concept_name_em()
            
            # 按涨跌幅降序排列，取前N个
            df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
            
            # 删除今天的旧数据（板块 + 成分股）
            print(f"🗑️ 删除当天旧数据...")
            # 1. 删除当天所有板块数据
            deleted_boards = db.query(ConceptBoard).filter(ConceptBoard.date == trade_date).delete()
            # 2. 删除当天所有成分股数据（保持数据干净）
            deleted_stocks = db.query(ConceptStock).filter(ConceptStock.date == trade_date).delete()
            print(f"   - 删除板块: {deleted_boards} 条")
            print(f"   - 删除成分股: {deleted_stocks} 条")
            
            # 存入数据库
            result = []
            for idx, row in df_sorted.iterrows():
                concept = ConceptBoard(
                    date=trade_date,  # 使用交易日期
                    board_name=row.get('板块名称', ''),
                    board_code=row.get('板块代码', ''),
                    rank=idx + 1,
                    change_percent=float(row.get('涨跌幅', 0)),
                    total_market_cap=float(row.get('总市值', 0)),
                    turnover_rate=float(row.get('换手率', 0)),
                    rise_count=int(row.get('上涨家数', 0)),
                    fall_count=int(row.get('下跌家数', 0)),
                    leading_stock=row.get('领涨股票', ''),
                    leading_stock_change=float(row.get('领涨股票涨跌幅', 0))
                )
                db.add(concept)
                result.append(concept.to_dict())
            
            db.commit()
            print(f"✅ 成功存入 {len(result)} 条概念板块数据")
            return result
            
        except Exception as e:
            db.rollback()
            print(f"获取热门概念失败: {e}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_all_concepts(start_date=None, end_date=None):
        """
        获取数据库中所有概念板块
        Args:
            start_date: 开始日期（可选），默认为最新交易日
            end_date: 结束日期（可选），默认为最新交易日
        """
        db = get_db()
        try:
            # 如果没有指定日期范围，默认查询最新交易日
            if not start_date and not end_date:
                latest_date = DataService.get_latest_trade_date()
                start_date = latest_date
                end_date = latest_date
            elif start_date and not end_date:
                end_date = start_date
            elif not start_date and end_date:
                start_date = end_date
            
            concepts = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.date >= start_date,
                    ConceptBoard.date <= end_date,
                    ConceptBoard.is_deleted == False
                )
            ).order_by(ConceptBoard.date.desc(), ConceptBoard.rank).all()
            
            return [item.to_dict() for item in concepts]
        finally:
            db.close()
    
    @staticmethod
    def get_concept_stocks(board_name, top_n=10, force_refresh=False, query_date=None):
        """
        获取概念板块的成分股（按涨跌幅排序）
        Args:
            board_name: 板块名称
            top_n: 获取前N个
            force_refresh: 是否强制刷新
            query_date: 查询日期，默认为最新交易日
        """
        # 如果没有指定查询日期，使用最新交易日
        if query_date is None:
            query_date = DataService.get_latest_trade_date()
        
        latest_trade_date = DataService.get_latest_trade_date()
        db = get_db()
        
        try:
            # 先查询数据库
            db_data = db.query(ConceptStock).filter(
                and_(
                    ConceptStock.date == query_date,
                    ConceptStock.board_name == board_name,
                    ConceptStock.is_deleted == False
                )
            ).order_by(ConceptStock.rank).all()
            
            # 如果数据库中有数据
            if len(db_data) > 0:
                # 数量匹配，直接返回
                if len(db_data) >= top_n:
                    print(f"✅ 使用缓存数据（日期: {query_date}，数量: {len(db_data)}）")
                    return [item.to_dict() for item in db_data[:top_n]]
                
                # 数量不足但不是最新交易日，也直接返回（历史数据）
                if query_date < latest_trade_date:
                    print(f"⚠️ 历史数据不足（日期: {query_date}，数量: {len(db_data)}，需要: {top_n}）")
                    return [item.to_dict() for item in db_data]
                
                # 数量不足且是最新交易日，如果不强制刷新也返回现有数据
                if not force_refresh:
                    print(f"⚠️ 数据不足（日期: {query_date}，数量: {len(db_data)}，需要: {top_n}）")
                    return [item.to_dict() for item in db_data]
            
            # 数据库没有数据
            # 如果查询的不是最新交易日，返回空（历史数据不调用接口）
            if query_date < latest_trade_date:
                print(f"❌ 无历史数据（日期: {query_date}）- 历史数据不调用接口")
                return []
            
            # 如果查询的是最新交易日，但强制刷新请求来自历史日期，拒绝
            if force_refresh and query_date < latest_trade_date:
                print(f"❌ 拒绝刷新历史数据（日期: {query_date}）- 接口只能获取实时数据")
                raise Exception("无法刷新历史数据，接口只提供实时数据")
            
            # 如果查询的是最新交易日，且没有数据或强制刷新，才调用接口
            if query_date == latest_trade_date or force_refresh:
                # 从接口获取最新数据
                print(f"🔄 从接口获取【{board_name}】成分股数据（交易日: {query_date}）...")
                df = ak.stock_board_concept_cons_em(symbol=board_name)
                
                # 按涨跌幅降序排列，取前N个
                df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
                
                # 删除旧数据
                db.query(ConceptStock).filter(
                    and_(
                        ConceptStock.date == query_date,
                        ConceptStock.board_name == board_name
                    )
                ).delete()
                
                # 存入数据库
                result = []
                for idx, row in df_sorted.iterrows():
                    stock = ConceptStock(
                        date=query_date,  # 使用交易日期
                        board_name=board_name,
                        stock_code=str(row.get('代码', '')),
                        stock_name=row.get('名称', ''),
                        rank=idx + 1,
                        latest_price=float(row.get('最新价', 0)),
                        change_percent=float(row.get('涨跌幅', 0)),
                        change_amount=float(row.get('涨跌额', 0)),
                        volume=float(row.get('成交量', 0)),
                        turnover=float(row.get('成交额', 0)),
                        amplitude=float(row.get('振幅', 0)),
                        high=float(row.get('最高', 0)),
                        low=float(row.get('最低', 0)),
                        open=float(row.get('今开', 0)),
                        close_yesterday=float(row.get('昨收', 0)),
                        turnover_rate=float(row.get('换手率', 0)),
                        pe_ratio=float(row.get('市盈率-动态', 0)) if pd.notna(row.get('市盈率-动态')) else None,
                        pb_ratio=float(row.get('市净率', 0)) if pd.notna(row.get('市净率')) else None
                    )
                    db.add(stock)
                    result.append(stock.to_dict())
                
                db.commit()
                print(f"✅ 成功存入 {len(result)} 条成分股数据")
                return result
            
            # 其他情况返回空
            print(f"❌ 无数据（日期: {query_date}）")
            return []
            
        except Exception as e:
            db.rollback()
            print(f"❌ 获取成分股失败: {e}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_board_statistics(start_date=None, end_date=None):
        """
        获取板块统计数据（涨停、跌停家数、近两周排名前5次数）
        Args:
            start_date: 开始日期，默认为最新交易日
            end_date: 结束日期，默认为最新交易日
        """
        # 如果没有指定日期范围，默认查询最新交易日
        if not start_date and not end_date:
            latest_date = DataService.get_latest_trade_date()
            start_date = latest_date
            end_date = latest_date
        elif start_date and not end_date:
            end_date = start_date
        elif not start_date and end_date:
            start_date = end_date
        
        db = get_db()
        
        try:
            # 获取指定日期范围的所有板块
            boards = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.date >= start_date,
                    ConceptBoard.date <= end_date,
                    ConceptBoard.is_deleted == False
                )
            ).order_by(ConceptBoard.date.desc(), ConceptBoard.rank).all()
            
            # 计算两周前的日期（基于查询结束日期）
            from datetime import datetime, timedelta
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
            two_weeks_ago = (end_date_obj - timedelta(days=14)).strftime('%Y-%m-%d')
            
            result = []
            for board in boards:
                # 查询该板块当天的所有股票
                stocks = db.query(ConceptStock).filter(
                    and_(
                        ConceptStock.date == board.date,
                        ConceptStock.board_name == board.board_name,
                        ConceptStock.is_deleted == False
                    )
                ).all()
                
                # 统计涨停和跌停（涨跌幅 >= 9.9% 视为涨停，<= -9.9% 视为跌停）
                limit_up_count = sum(1 for s in stocks if s.change_percent >= 9.9)
                limit_down_count = sum(1 for s in stocks if s.change_percent <= -9.9)
                
                # 统计近两周该板块排名前5的次数（基于该记录的日期）
                top5_count = db.query(ConceptBoard).filter(
                    and_(
                        ConceptBoard.board_name == board.board_name,
                        ConceptBoard.date >= two_weeks_ago,
                        ConceptBoard.date <= board.date,
                        ConceptBoard.rank <= 5,
                        ConceptBoard.is_deleted == False
                    )
                ).count()
                
                board_dict = board.to_dict()
                board_dict['limit_up_count'] = limit_up_count
                board_dict['limit_down_count'] = limit_down_count
                board_dict['total_stocks'] = len(stocks)
                board_dict['top5_count_2weeks'] = top5_count  # 近两周排名前5次数
                result.append(board_dict)
            
            return result
            
        finally:
            db.close()
    
    @staticmethod
    def init_all_concept_stocks(top_n=20):
        """
        一键初始化所有概念板块的成分股
        Args:
            top_n: 每个板块获取前N只股票
        Returns:
            dict: 包含成功、失败、总数的统计信息
        """
        trade_date = DataService.get_latest_trade_date()  # 使用交易日期
        db = get_db()
        
        try:
            # 获取今日所有板块
            boards = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.date == trade_date,
                    ConceptBoard.is_deleted == False
                )
            ).all()
            
            if not boards:
                return {
                    'success': False,
                    'message': '没有找到概念板块数据，请先获取热门概念',
                    'total': 0,
                    'success_count': 0,
                    'failed_count': 0,
                    'failed_boards': []
                }
            
            # 提前提取板块名称，避免session失效问题
            board_names = [board.board_name for board in boards]
            total = len(board_names)
            success_count = 0
            failed_count = 0
            failed_boards = []
            
            print(f"开始初始化 {total} 个概念板块的成分股（交易日: {trade_date}）...")
            
            for idx, board_name in enumerate(board_names, 1):
                try:
                    print(f"[{idx}/{total}] 正在获取【{board_name}】成分股...")
                    
                    # 检查是否已存在
                    existing = db.query(ConceptStock).filter(
                        and_(
                            ConceptStock.date == trade_date,
                            ConceptStock.board_name == board_name
                        )
                    ).count()
                    
                    if existing >= top_n:
                        print(f"  ✓ 【{board_name}】已存在 {existing} 条数据，跳过")
                        success_count += 1
                        continue
                    
                    # 删除旧数据
                    if existing > 0:
                        db.query(ConceptStock).filter(
                            and_(
                                ConceptStock.date == trade_date,
                                ConceptStock.board_name == board_name
                            )
                        ).delete()
                        db.commit()
                    
                    # 获取成分股数据
                    df = ak.stock_board_concept_cons_em(symbol=board_name)
                    df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
                    
                    # 存入数据库
                    for rank_idx, row in enumerate(df_sorted.iterrows(), 1):
                        _, row_data = row
                        stock = ConceptStock(
                            date=trade_date,  # 使用交易日期
                            board_name=board_name,
                            stock_code=str(row_data.get('代码', '')),
                            stock_name=row_data.get('名称', ''),
                            rank=rank_idx,
                            latest_price=float(row_data.get('最新价', 0)),
                            change_percent=float(row_data.get('涨跌幅', 0)),
                            change_amount=float(row_data.get('涨跌额', 0)),
                            volume=float(row_data.get('成交量', 0)),
                            turnover=float(row_data.get('成交额', 0)),
                            amplitude=float(row_data.get('振幅', 0)),
                            high=float(row_data.get('最高', 0)),
                            low=float(row_data.get('最低', 0)),
                            open=float(row_data.get('今开', 0)),
                            close_yesterday=float(row_data.get('昨收', 0)),
                            turnover_rate=float(row_data.get('换手率', 0)),
                            pe_ratio=float(row_data.get('市盈率-动态', 0)) if pd.notna(row_data.get('市盈率-动态')) else None,
                            pb_ratio=float(row_data.get('市净率', 0)) if pd.notna(row_data.get('市净率')) else None
                        )
                        db.add(stock)
                    
                    db.commit()
                    success_count += 1
                    print(f"  ✓ 【{board_name}】成功，存入 {len(df_sorted)} 条数据")
                    
                except Exception as e:
                    db.rollback()
                    failed_count += 1
                    failed_boards.append(board_name)
                    print(f"  ✗ 【{board_name}】失败: {str(e)}")
                    continue
            
            result = {
                'success': True,
                'message': f'初始化完成！成功 {success_count} 个，失败 {failed_count} 个',
                'total': total,
                'success_count': success_count,
                'failed_count': failed_count,
                'failed_boards': failed_boards
            }
            
            print(f"\n初始化完成！总计: {total}, 成功: {success_count}, 失败: {failed_count}")
            return result
            
        except Exception as e:
            db.rollback()
            print(f"批量初始化失败: {e}")
            return {
                'success': False,
                'message': f'初始化失败: {str(e)}',
                'total': 0,
                'success_count': 0,
                'failed_count': 0,
                'failed_boards': []
            }
        finally:
            db.close()


if __name__ == "__main__":
    # 测试
    service = DataService()
    
    # 测试获取热门概念
    print("测试获取热门概念...")
    concepts = service.get_hot_concepts(top_n=10)
    print(f"获取到 {len(concepts)} 个热门概念")
    
    # 测试获取成分股
    if concepts:
        board_name = concepts[0]['board_name']
        print(f"\n测试获取【{board_name}】成分股...")
        stocks = service.get_concept_stocks(board_name, top_n=10)
        print(f"获取到 {len(stocks)} 只成分股")
    
    # 测试统计数据
    print("\n测试获取板块统计...")
    stats = service.get_board_statistics()
    print(f"获取到 {len(stats)} 个板块的统计数据")

