"""
营业部龙虎榜交易记录服务
"""
import akshare as ak
import pandas as pd
from datetime import datetime
from database import get_db, TradingDepartment, DepartmentAlias, DepartmentTradingRecord
from sqlalchemy import and_, or_


class DepartmentService:
    """营业部服务类"""
    
    @staticmethod
    def sync_departments():
        """
        同步所有营业部数据
        从AkShare获取并更新到数据库(覆盖更新,不删除)
        """
        db = get_db()
        try:
            print("开始同步营业部数据...")
            
            # 调用AkShare接口获取营业部数据(查询最近7天即可)
            from datetime import timedelta
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            
            df = ak.stock_lhb_hyyyb_em(
                start_date=start_date.strftime('%Y%m%d'), 
                end_date=end_date.strftime('%Y%m%d')
            )
            
            if df is None or df.empty:
                return {
                    'success': False,
                    'message': '未获取到营业部数据',
                    'total': 0
                }
            
            # 提取唯一的营业部
            # 根据接口返回的列名调整
            if '营业部名称' in df.columns and '营业部代码' in df.columns:
                dept_df = df[['营业部代码', '营业部名称']].drop_duplicates()
            else:
                # 尝试其他可能的列名
                print("列名:", df.columns.tolist())
                return {
                    'success': False,
                    'message': '接口返回数据格式不匹配',
                    'total': 0
                }
            
            added_count = 0
            updated_count = 0
            
            # 先去重，避免同一批次中的重复数据
            dept_df = dept_df.drop_duplicates(subset=['营业部代码'])
            
            for _, row in dept_df.iterrows():
                dept_code = str(row['营业部代码'])
                dept_name = str(row['营业部名称'])
                
                try:
                    # 查询是否已存在
                    existing = db.query(TradingDepartment).filter(
                        TradingDepartment.dept_code == dept_code
                    ).first()
                    
                    if existing:
                        # 更新营业部名称
                        existing.dept_name = dept_name
                        existing.updated_at = datetime.now()
                        updated_count += 1
                    else:
                        # 新增
                        new_dept = TradingDepartment(
                            dept_code=dept_code,
                            dept_name=dept_name
                        )
                        db.add(new_dept)
                        added_count += 1
                    
                    # 每条记录立即提交，避免批量操作时的并发问题
                    db.commit()
                    
                except Exception as e:
                    db.rollback()
                    print(f"处理营业部 {dept_code} 时出错: {str(e)}")
                    # 继续处理下一个
                    continue
            
            print(f"同步完成: 新增 {added_count} 个, 更新 {updated_count} 个")
            
            return {
                'success': True,
                'message': f'同步成功',
                'total': added_count + updated_count,
                'added': added_count,
                'updated': updated_count
            }
            
        except Exception as e:
            db.rollback()
            print(f"同步营业部失败: {e}")
            return {
                'success': False,
                'message': str(e),
                'total': 0
            }
        finally:
            db.close()
    
    @staticmethod
    def get_all_departments(keyword=None):
        """
        获取所有营业部列表
        支持关键词搜索(营业部名称或别名)
        """
        db = get_db()
        try:
            if keyword:
                # 搜索营业部名称或别名
                # 先查询别名匹配的dept_code
                alias_matches = db.query(DepartmentAlias.dept_code).filter(
                    DepartmentAlias.alias.like(f'%{keyword}%')
                ).all()
                
                alias_dept_codes = [a.dept_code for a in alias_matches]
                
                # 查询营业部(名称匹配或dept_code在别名匹配列表中)
                query = db.query(TradingDepartment).filter(
                    or_(
                        TradingDepartment.dept_name.like(f'%{keyword}%'),
                        TradingDepartment.dept_code.in_(alias_dept_codes)
                    )
                )
            else:
                query = db.query(TradingDepartment)
            
            departments = query.order_by(TradingDepartment.dept_name).all()
            
            result = []
            for dept in departments:
                dept_dict = dept.to_dict()
                
                # 查询该营业部的所有别名
                aliases = db.query(DepartmentAlias).filter(
                    DepartmentAlias.dept_code == dept.dept_code
                ).all()
                
                dept_dict['aliases'] = [alias.alias for alias in aliases]
                result.append(dept_dict)
            
            return result
            
        finally:
            db.close()
    
    @staticmethod
    def add_alias(dept_code, alias):
        """
        为营业部添加别名
        """
        db = get_db()
        try:
            # 查询营业部是否存在
            dept = db.query(TradingDepartment).filter(
                TradingDepartment.dept_code == dept_code
            ).first()
            
            if not dept:
                return {
                    'success': False,
                    'message': '营业部不存在'
                }
            
            # 检查别名是否已存在
            existing = db.query(DepartmentAlias).filter(
                and_(
                    DepartmentAlias.dept_code == dept_code,
                    DepartmentAlias.alias == alias
                )
            ).first()
            
            if existing:
                return {
                    'success': False,
                    'message': '别名已存在'
                }
            
            # 添加别名
            new_alias = DepartmentAlias(
                dept_code=dept_code,
                alias=alias
            )
            db.add(new_alias)
            db.commit()
            
            return {
                'success': True,
                'message': '别名添加成功'
            }
            
        except Exception as e:
            db.rollback()
            return {
                'success': False,
                'message': str(e)
            }
        finally:
            db.close()
    
    @staticmethod
    def delete_alias(alias_id):
        """删除别名"""
        db = get_db()
        try:
            alias = db.query(DepartmentAlias).filter(
                DepartmentAlias.id == alias_id
            ).first()
            
            if not alias:
                return {
                    'success': False,
                    'message': '别名不存在'
                }
            
            db.delete(alias)
            db.commit()
            
            return {
                'success': True,
                'message': '别名删除成功'
            }
            
        except Exception as e:
            db.rollback()
            return {
                'success': False,
                'message': str(e)
            }
        finally:
            db.close()
    
    @staticmethod
    def get_department_trading_records(dept_code, force_refresh=False):
        """
        获取营业部的交易记录
        按股票分组,每组显示最新的记录
        """
        db = get_db()
        try:
            # 如果强制刷新,先清空该营业部的历史记录
            if force_refresh:
                db.query(DepartmentTradingRecord).filter(
                    DepartmentTradingRecord.dept_code == dept_code
                ).delete()
                db.commit()
            
            # 查询数据库是否已有数据
            existing_count = db.query(DepartmentTradingRecord).filter(
                DepartmentTradingRecord.dept_code == dept_code
            ).count()
            
            if existing_count == 0 or force_refresh:
                # 从AkShare获取数据
                print(f"从接口获取营业部 {dept_code} 的交易记录...")
                df = ak.stock_lhb_yyb_detail_em(symbol=dept_code)
                
                if df is None or df.empty:
                    return {
                        'success': False,
                        'message': '未获取到交易记录',
                        'data': []
                    }
                
                # 存入数据库
                import numpy as np
                
                def safe_float(value, default=None):
                    """安全转换为float,处理nan和None"""
                    if value is None or (isinstance(value, float) and np.isnan(value)):
                        return default
                    try:
                        return float(value)
                    except (ValueError, TypeError):
                        return default
                
                def safe_int(value, default=None):
                    """安全转换为int,处理nan和None"""
                    if value is None or (isinstance(value, float) and np.isnan(value)):
                        return default
                    try:
                        return int(value)
                    except (ValueError, TypeError):
                        return default
                
                def safe_str(value, default=''):
                    """安全转换为str,处理nan和None"""
                    if value is None or (isinstance(value, float) and np.isnan(value)):
                        return default
                    return str(value)
                
                for _, row in df.iterrows():
                    record = DepartmentTradingRecord(
                        dept_code=dept_code,
                        dept_name=safe_str(row.get('营业部名称')),
                        stock_code=safe_str(row.get('股票代码')),
                        stock_name=safe_str(row.get('股票名称')),
                        trade_date=safe_str(row.get('交易日期')),
                        direction=safe_str(row.get('买卖方向', '')),
                        rank=safe_int(row.get('排名')),
                        buy_amount=safe_float(row.get('买入金额')),
                        sell_amount=safe_float(row.get('卖出金额')),
                        net_amount=safe_float(row.get('净额')),
                        reason=safe_str(row.get('上榜原因')),
                        change_percent=safe_float(row.get('涨跌幅')),
                        close_price=safe_float(row.get('收盘价', None)),
                        # 后续涨跌幅字段
                        change_1d=safe_float(row.get('1日后涨跌幅')),
                        change_2d=safe_float(row.get('2日后涨跌幅')),
                        change_3d=safe_float(row.get('3日后涨跌幅')),
                        change_5d=safe_float(row.get('5日后涨跌幅')),
                        change_10d=safe_float(row.get('10日后涨跌幅')),
                        change_20d=safe_float(row.get('20日后涨跌幅')),
                        change_30d=safe_float(row.get('30日后涨跌幅'))
                    )
                    db.add(record)
                
                db.commit()
                print(f"成功存入 {len(df)} 条交易记录")
            
            # 查询数据库,按股票分组
            # 使用子查询找出每个股票的最新交易日期
            from sqlalchemy import func
            
            subquery = db.query(
                DepartmentTradingRecord.stock_code,
                func.max(DepartmentTradingRecord.trade_date).label('latest_date')
            ).filter(
                DepartmentTradingRecord.dept_code == dept_code
            ).group_by(DepartmentTradingRecord.stock_code).subquery()
            
            # 查询每个股票的最新记录
            records = db.query(DepartmentTradingRecord).join(
                subquery,
                and_(
                    DepartmentTradingRecord.stock_code == subquery.c.stock_code,
                    DepartmentTradingRecord.trade_date == subquery.c.latest_date
                )
            ).filter(
                DepartmentTradingRecord.dept_code == dept_code
            ).order_by(
                DepartmentTradingRecord.trade_date.desc()
            ).all()
            
            result = [record.to_dict() for record in records]
            
            return {
                'success': True,
                'message': 'success',
                'data': result
            }
            
        except Exception as e:
            db.rollback()
            print(f"获取交易记录失败: {e}")
            return {
                'success': False,
                'message': str(e),
                'data': []
            }
        finally:
            db.close()
    
    @staticmethod
    def get_stock_trading_history(dept_code, stock_code):
        """
        获取营业部对某只股票的所有交易历史
        """
        db = get_db()
        try:
            records = db.query(DepartmentTradingRecord).filter(
                and_(
                    DepartmentTradingRecord.dept_code == dept_code,
                    DepartmentTradingRecord.stock_code == stock_code
                )
            ).order_by(
                DepartmentTradingRecord.trade_date.desc()
            ).all()
            
            return [record.to_dict() for record in records]
            
        finally:
            db.close()

