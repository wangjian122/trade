"""
数据服务层 - 负责获取和存储数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime
from sqlalchemy import and_
from database import get_db, ConceptBoard, ConceptStock


class DataService:
    
    @staticmethod
    def get_hot_concepts(top_n=10, force_refresh=False):
        """
        获取热门概念板块（按涨跌幅排序）
        Args:
            top_n: 获取前N个
            force_refresh: 是否强制刷新
        """
        today = datetime.now().strftime('%Y-%m-%d')
        db = get_db()
        
        try:
            # 先查询数据库
            if not force_refresh:
                db_data = db.query(ConceptBoard).filter(
                    and_(
                        ConceptBoard.date == today,
                        ConceptBoard.is_deleted == False
                    )
                ).order_by(ConceptBoard.rank).all()
                
                # 如果数据库中有数据且数量匹配，直接返回
                if len(db_data) == top_n:
                    return [item.to_dict() for item in db_data]
            
            # 否则从接口获取最新数据
            print(f"从接口获取热门概念板块数据...")
            df = ak.stock_board_concept_name_em()
            
            # 按涨跌幅降序排列，取前N个
            df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
            
            # 删除今天的旧数据
            db.query(ConceptBoard).filter(ConceptBoard.date == today).delete()
            
            # 存入数据库
            result = []
            for idx, row in df_sorted.iterrows():
                concept = ConceptBoard(
                    date=today,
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
            print(f"成功存入 {len(result)} 条概念板块数据")
            return result
            
        except Exception as e:
            db.rollback()
            print(f"获取热门概念失败: {e}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_all_concepts():
        """获取数据库中所有概念板块"""
        db = get_db()
        try:
            concepts = db.query(ConceptBoard).filter(
                ConceptBoard.is_deleted == False
            ).order_by(ConceptBoard.date.desc(), ConceptBoard.rank).all()
            
            return [item.to_dict() for item in concepts]
        finally:
            db.close()
    
    @staticmethod
    def get_concept_stocks(board_name, top_n=10, force_refresh=False):
        """
        获取概念板块的成分股（按涨跌幅排序）
        Args:
            board_name: 板块名称
            top_n: 获取前N个
            force_refresh: 是否强制刷新
        """
        today = datetime.now().strftime('%Y-%m-%d')
        db = get_db()
        
        try:
            # 先查询数据库
            if not force_refresh:
                db_data = db.query(ConceptStock).filter(
                    and_(
                        ConceptStock.date == today,
                        ConceptStock.board_name == board_name,
                        ConceptStock.is_deleted == False
                    )
                ).order_by(ConceptStock.rank).all()
                
                # 如果数据库中有数据且数量匹配，直接返回
                if len(db_data) == top_n:
                    return [item.to_dict() for item in db_data]
                elif len(db_data) > 0:
                    # 数量不匹配，删除旧数据
                    db.query(ConceptStock).filter(
                        and_(
                            ConceptStock.date == today,
                            ConceptStock.board_name == board_name
                        )
                    ).delete()
                    db.commit()
            
            # 从接口获取最新数据
            print(f"从接口获取【{board_name}】成分股数据...")
            df = ak.stock_board_concept_cons_em(symbol=board_name)
            
            # 按涨跌幅降序排列，取前N个
            df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(top_n)
            
            # 存入数据库
            result = []
            for idx, row in df_sorted.iterrows():
                stock = ConceptStock(
                    date=today,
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
                    volume_ratio=float(row.get('量比', 0)),
                    turnover_rate=float(row.get('换手率', 0)),
                    pe_ratio=float(row.get('市盈率-动态', 0)) if pd.notna(row.get('市盈率-动态')) else None,
                    total_market_cap=float(row.get('总市值', 0))
                )
                db.add(stock)
                result.append(stock.to_dict())
            
            db.commit()
            print(f"成功存入 {len(result)} 条成分股数据")
            return result
            
        except Exception as e:
            db.rollback()
            print(f"获取成分股失败: {e}")
            raise
        finally:
            db.close()
    
    @staticmethod
    def get_board_statistics():
        """获取板块统计数据（涨停、跌停家数）"""
        today = datetime.now().strftime('%Y-%m-%d')
        db = get_db()
        
        try:
            # 获取今日所有板块
            boards = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.date == today,
                    ConceptBoard.is_deleted == False
                )
            ).all()
            
            result = []
            for board in boards:
                # 查询该板块的所有股票
                stocks = db.query(ConceptStock).filter(
                    and_(
                        ConceptStock.date == today,
                        ConceptStock.board_name == board.board_name,
                        ConceptStock.is_deleted == False
                    )
                ).all()
                
                # 统计涨停和跌停（涨跌幅 >= 9.9% 视为涨停，<= -9.9% 视为跌停）
                limit_up_count = sum(1 for s in stocks if s.change_percent >= 9.9)
                limit_down_count = sum(1 for s in stocks if s.change_percent <= -9.9)
                
                board_dict = board.to_dict()
                board_dict['limit_up_count'] = limit_up_count
                board_dict['limit_down_count'] = limit_down_count
                board_dict['total_stocks'] = len(stocks)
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
        today = datetime.now().strftime('%Y-%m-%d')
        db = get_db()
        
        try:
            # 获取今日所有板块
            boards = db.query(ConceptBoard).filter(
                and_(
                    ConceptBoard.date == today,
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
            
            total = len(boards)
            success_count = 0
            failed_count = 0
            failed_boards = []
            
            print(f"开始初始化 {total} 个概念板块的成分股...")
            
            for idx, board in enumerate(boards, 1):
                board_name = board.board_name
                try:
                    print(f"[{idx}/{total}] 正在获取【{board_name}】成分股...")
                    
                    # 检查是否已存在
                    existing = db.query(ConceptStock).filter(
                        and_(
                            ConceptStock.date == today,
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
                                ConceptStock.date == today,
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
                            date=today,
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
                            volume_ratio=float(row_data.get('量比', 0)),
                            turnover_rate=float(row_data.get('换手率', 0)),
                            pe_ratio=float(row_data.get('市盈率-动态', 0)) if pd.notna(row_data.get('市盈率-动态')) else None,
                            total_market_cap=float(row_data.get('总市值', 0))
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

