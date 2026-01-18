"""
Flask Web应用 - 主程序
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from data_service import DataService
from database import init_db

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


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

