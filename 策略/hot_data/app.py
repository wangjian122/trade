"""
Flask Web应用 - 主程序
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from data_service import DataService
from analysis_service import WyckoffAnalysisService
from department_service import DepartmentService
from database import init_db, get_db, StockAnalysisResult
from sqlalchemy import and_

app = Flask(__name__)
CORS(app)

# 初始化数据库
init_db()

# 首页
@app.route('/')
def index():
    return render_template('index.html')


# API: 获取热门概念板块
@app.route('/api/hot-concepts', methods=['GET'])
def get_hot_concepts():
    try:
        top_n = request.args.get('top_n', 10, type=int)
        force_refresh = request.args.get('force_refresh', 'false').lower() == 'true'
        
        data = DataService.get_hot_concepts(top_n=top_n, force_refresh=force_refresh)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取所有概念板块
@app.route('/api/all-concepts', methods=['GET'])
def get_all_concepts():
    try:
        # 支持日期范围查询
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)
        
        data = DataService.get_all_concepts(start_date=start_date, end_date=end_date)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取概念板块成分股
@app.route('/api/concept-stocks', methods=['GET'])
def get_concept_stocks():
    try:
        board_name = request.args.get('board_name')
        if not board_name:
            return jsonify({
                'code': 400,
                'message': '缺少参数: board_name',
                'data': None
            }), 400
        
        top_n = request.args.get('top_n', 20, type=int)
        force_refresh = request.args.get('force_refresh', 'false').lower() == 'true'
        query_date = request.args.get('query_date', None)  # 新增：支持查询指定日期
        
        data = DataService.get_concept_stocks(
            board_name=board_name,
            top_n=top_n,
            force_refresh=force_refresh,
            query_date=query_date
        )
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取板块统计数据
@app.route('/api/board-statistics', methods=['GET'])
def get_board_statistics():
    try:
        # 支持日期范围查询，默认最新交易日
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)
        
        data = DataService.get_board_statistics(start_date=start_date, end_date=end_date)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 一键初始化所有成分股
@app.route('/api/init-all-stocks', methods=['POST'])
def init_all_stocks():
    try:
        top_n = request.json.get('top_n', 20) if request.json else 20
        
        result = DataService.init_all_concept_stocks(top_n=top_n)
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 同步交易日历
@app.route('/api/sync-trading-calendar', methods=['POST'])
def sync_trading_calendar():
    try:
        years = request.json.get('years', 3) if request.json else 3
        
        result = DataService.sync_trading_calendar(years=years)
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取最新交易日
@app.route('/api/latest-trade-date', methods=['GET'])
def get_latest_trade_date():
    try:
        trade_date = DataService.get_latest_trade_date()
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': {
                'trade_date': trade_date
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 分析单只股票
@app.route('/api/analyze-stock', methods=['POST'])
def analyze_stock():
    try:
        data = request.json
        stock_code = data.get('stock_code')
        trade_date = data.get('trade_date', None)
        
        if not stock_code:
            return jsonify({
                'code': 400,
                'message': '股票代码不能为空',
                'data': None
            }), 400
        
        # 执行分析
        result = WyckoffAnalysisService.analyze_stock(stock_code, trade_date)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 批量分析成分股
@app.route('/api/analyze-concept-stocks', methods=['POST'])
def analyze_concept_stocks():
    try:
        data = request.json
        board_name = data.get('board_name')
        trade_date = data.get('trade_date', None)
        
        if not board_name:
            return jsonify({
                'code': 400,
                'message': '板块名称不能为空',
                'data': None
            }), 400
        
        if not trade_date:
            trade_date = DataService.get_latest_trade_date()
        
        # 获取该板块的成分股
        concept_stocks_data = DataService.get_concept_stocks(board_name=board_name, query_date=trade_date)
        
        if not concept_stocks_data or len(concept_stocks_data) == 0:
            return jsonify({
                'code': 404,
                'message': '未找到该板块的成分股',
                'data': None
            }), 404
        
        # 提取股票代码
        stock_codes = [stock['stock_code'] for stock in concept_stocks_data]
        
        # 批量分析
        results = WyckoffAnalysisService.analyze_multiple_stocks(stock_codes, trade_date)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': {
                'board_name': board_name,
                'total': len(results),
                'results': results
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 查询分析结果
@app.route('/api/analysis-results', methods=['GET'])
def get_analysis_results():
    try:
        stock_code = request.args.get('stock_code', None)
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)
        pass_status = request.args.get('pass_status', None)  # passed/warning/failed
        
        db = get_db()
        query = db.query(StockAnalysisResult)
        
        if stock_code:
            query = query.filter(StockAnalysisResult.stock_code == stock_code)
        if start_date:
            query = query.filter(StockAnalysisResult.analysis_date >= start_date)
        if end_date:
            query = query.filter(StockAnalysisResult.analysis_date <= end_date)
        if pass_status:
            query = query.filter(StockAnalysisResult.pass_status == pass_status)
        
        results = query.order_by(StockAnalysisResult.analysis_date.desc(), 
                                 StockAnalysisResult.total_score.desc()).all()
        
        data = [result.to_dict() for result in results]
        
        db.close()
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# ==================== 营业部龙虎榜功能 ====================

# API: 同步营业部列表
@app.route('/api/sync-departments', methods=['POST'])
def sync_departments():
    try:
        result = DepartmentService.sync_departments()
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取营业部列表
@app.route('/api/departments', methods=['GET'])
def get_departments():
    try:
        keyword = request.args.get('keyword', None)
        data = DepartmentService.get_all_departments(keyword=keyword)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 添加别名
@app.route('/api/department-alias', methods=['POST'])
def add_department_alias():
    try:
        data = request.json
        dept_code = data.get('dept_code')
        alias = data.get('alias')
        
        if not dept_code or not alias:
            return jsonify({
                'code': 400,
                'message': '营业部代码和别名不能为空',
                'data': None
            }), 400
        
        result = DepartmentService.add_alias(dept_code, alias)
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 删除别名
@app.route('/api/department-alias/<int:alias_id>', methods=['DELETE'])
def delete_department_alias(alias_id):
    try:
        result = DepartmentService.delete_alias(alias_id)
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取营业部交易记录
@app.route('/api/department-records', methods=['GET'])
def get_department_records():
    try:
        dept_code = request.args.get('dept_code')
        force_refresh = request.args.get('force_refresh', 'false').lower() == 'true'
        
        if not dept_code:
            return jsonify({
                'code': 400,
                'message': '营业部代码不能为空',
                'data': None
            }), 400
        
        result = DepartmentService.get_department_trading_records(dept_code, force_refresh)
        
        return jsonify({
            'code': 200 if result['success'] else 500,
            'message': result['message'],
            'data': result.get('data', [])
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


# API: 获取股票交易历史
@app.route('/api/stock-trading-history', methods=['GET'])
def get_stock_trading_history():
    try:
        dept_code = request.args.get('dept_code')
        stock_code = request.args.get('stock_code')
        
        if not dept_code or not stock_code:
            return jsonify({
                'code': 400,
                'message': '营业部代码和股票代码不能为空',
                'data': None
            }), 400
        
        data = DepartmentService.get_stock_trading_history(dept_code, stock_code)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500




# ========== 纪要回测相关接口 ==========

@app.route('/api/backtest/run', methods=['POST'])
def run_backtest():
    """运行纪要回测"""
    try:
        data = request.get_json()
        stock_code = data.get('stock_code', '').strip()
        stock_name = data.get('stock_name', '').strip()  # 可选参数
        start_date = data.get('start_date', '')
        end_date = data.get('end_date', '')
        initial_cash = float(data.get('initial_cash', 100000))
        
        # 只要求股票代码和日期范围，名称可选
        if not all([stock_code, start_date, end_date]):
            return jsonify({
                'code': 400,
                'message': '参数不完整，需要股票代码、起止日期',
                'data': None
            })
        
        from backtest_service import BacktestService
        service = BacktestService()
        
        result = service.run_backtest(
            stock_code=stock_code,
            stock_name=stock_name if stock_name else None,  # 如果为空则传None，自动获取
            start_date=start_date,
            end_date=end_date,
            initial_cash=initial_cash
        )
        
        if result['success']:
            return jsonify({
                'code': 200,
                'message': '回测完成',
                'data': result
            })
        else:
            return jsonify({
                'code': 500,
                'message': result.get('message', '回测失败'),
                'data': None
            })
            
    except Exception as e:
        logger.error(f"回测失败: {e}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'回测失败: {str(e)}',
            'data': None
        })


@app.route('/api/backtest/history', methods=['GET'])
def get_backtest_history():
    """获取回测历史记录"""
    try:
        stock_code = request.args.get('stock_code', '').strip()
        
        from backtest_service import BacktestService
        service = BacktestService()
        
        results = service.get_backtest_history(stock_code if stock_code else None)
        
        return jsonify({
            'code': 200,
            'message': '查询成功',
            'data': results
        })
        
    except Exception as e:
        logger.error(f"获取回测历史失败: {e}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}',
            'data': []
        })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

