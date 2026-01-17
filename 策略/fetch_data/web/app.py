"""
消闲派交易记录查看器
读取Excel数据并提供Web界面展示
"""
from flask import Flask, render_template, jsonify, request
import pandas as pd
import os
import glob
from datetime import datetime

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# 全局数据缓存
data_cache = {
    'df': None,
    'excel_file': None,
    'last_load': None
}


def find_latest_excel():
    """查找最新的消闲派Excel文件"""
    parent_dir = os.path.dirname(os.path.dirname(__file__))
    excel_files = glob.glob(os.path.join(parent_dir, '消闲派_*.xlsx'))
    
    if not excel_files:
        return None
    
    # 按修改时间排序，返回最新的
    excel_files.sort(key=os.path.getmtime, reverse=True)
    return excel_files[0]


def load_data():
    """加载Excel数据"""
    excel_file = find_latest_excel()
    
    if not excel_file:
        return None, "未找到消闲派Excel文件"
    
    try:
        df = pd.read_excel(excel_file, engine='openpyxl')
        
        # 缓存数据
        data_cache['df'] = df
        data_cache['excel_file'] = excel_file
        data_cache['last_load'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return df, None
    except Exception as e:
        return None, f"读取Excel文件失败: {str(e)}"


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/load')
def api_load():
    """加载数据"""
    df, error = load_data()
    
    if error:
        return jsonify({
            'success': False,
            'message': error
        })
    
    # 获取数据信息
    info = {
        'success': True,
        'total_records': len(df),
        'columns': list(df.columns),
        'excel_file': os.path.basename(data_cache['excel_file']),
        'last_load': data_cache['last_load']
    }
    
    # 获取股票列表
    if '股票代码' in df.columns:
        stock_col = '股票代码'
    elif '代码' in df.columns:
        stock_col = '代码'
    else:
        stock_col = df.columns[0]
    
    if '股票名称' in df.columns:
        name_col = '股票名称'
    elif '名称' in df.columns:
        name_col = '名称'
    else:
        name_col = None
    
    # 统计每个股票的记录数
    stock_counts = df[stock_col].value_counts()
    stocks = []
    
    for code in stock_counts.index:
        stock_data = df[df[stock_col] == code].iloc[0]
        stocks.append({
            'code': str(code),
            'name': str(stock_data[name_col]) if name_col else str(code),
            'count': int(stock_counts[code])
        })
    
    info['stocks'] = stocks
    
    return jsonify(info)


@app.route('/api/data')
def api_data():
    """获取数据列表"""
    df = data_cache.get('df')
    
    if df is None:
        return jsonify({
            'success': False,
            'message': '数据未加载，请先加载数据'
        })
    
    try:
        # 获取参数
        stock_code = request.args.get('stock', '')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 50))
        
        # 筛选数据
        filtered_df = df.copy()
        
        if stock_code:
            # 查找股票代码列
            code_col = None
            for col in ['股票代码', '代码', 'code']:
                if col in filtered_df.columns:
                    code_col = col
                    break
            
            if code_col:
                filtered_df = filtered_df[filtered_df[code_col].astype(str) == stock_code]
        
        # 按日期排序（降序，最新的在前）
        date_col = None
        for col in ['日期', '交易日期', 'date', '上榜日']:
            if col in filtered_df.columns:
                date_col = col
                break
        
        if date_col:
            filtered_df = filtered_df.sort_values(by=date_col, ascending=False)
        
        # 分页
        total = len(filtered_df)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_df = filtered_df.iloc[start_idx:end_idx]
        
        # 转换为记录
        records = []
        for _, row in page_df.iterrows():
            record = {}
            for col in page_df.columns:
                val = row[col]
                if pd.isna(val):
                    record[col] = None
                elif isinstance(val, (pd.Timestamp, datetime)):
                    record[col] = val.strftime('%Y-%m-%d')
                elif isinstance(val, (int, float)):
                    record[col] = float(val) if not pd.isna(val) else None
                else:
                    record[col] = str(val)
            records.append(record)
        
        return jsonify({
            'success': True,
            'data': records,
            'columns': list(page_df.columns),
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取数据失败: {str(e)}'
        })


@app.route('/api/stock/<stock_code>')
def api_stock_detail(stock_code):
    """获取单个股票的详细统计"""
    df = data_cache.get('df')
    
    if df is None:
        return jsonify({
            'success': False,
            'message': '数据未加载'
        })
    
    try:
        # 查找股票代码列
        code_col = None
        for col in ['股票代码', '代码', 'code']:
            if col in df.columns:
                code_col = col
                break
        
        if not code_col:
            return jsonify({
                'success': False,
                'message': '未找到股票代码列'
            })
        
        # 筛选该股票数据
        stock_df = df[df[code_col].astype(str) == stock_code].copy()
        
        if stock_df.empty:
            return jsonify({
                'success': False,
                'message': f'未找到股票 {stock_code} 的数据'
            })
        
        # 按日期排序
        date_col = None
        for col in ['日期', '交易日期', 'date', '上榜日']:
            if col in stock_df.columns:
                date_col = col
                break
        
        if date_col:
            stock_df = stock_df.sort_values(by=date_col, ascending=False)
        
        # 统计信息
        stats = {
            'total_records': len(stock_df),
        }
        
        # 尝试统计买入卖出金额
        for col in stock_df.columns:
            if '买入' in col and '金额' in col:
                try:
                    total = stock_df[col].sum()
                    stats['total_buy'] = float(total)
                except:
                    pass
            elif '卖出' in col and '金额' in col:
                try:
                    total = stock_df[col].sum()
                    stats['total_sell'] = float(total)
                except:
                    pass
        
        # 获取最早和最晚交易日期
        if date_col:
            try:
                stats['first_date'] = stock_df[date_col].min()
                stats['last_date'] = stock_df[date_col].max()
                
                # 转换为字符串
                if isinstance(stats['first_date'], pd.Timestamp):
                    stats['first_date'] = stats['first_date'].strftime('%Y-%m-%d')
                if isinstance(stats['last_date'], pd.Timestamp):
                    stats['last_date'] = stats['last_date'].strftime('%Y-%m-%d')
            except:
                pass
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取股票统计失败: {str(e)}'
        })


if __name__ == '__main__':
    print("="*60)
    print("消闲派交易记录查看器")
    print("="*60)
    print("正在启动Web服务器...")
    
    # 尝试加载数据
    df, error = load_data()
    if error:
        print(f"警告: {error}")
    else:
        print(f"✓ 已加载数据文件: {os.path.basename(data_cache['excel_file'])}")
        print(f"✓ 总记录数: {len(df)}")
    
    print("\n访问地址: http://127.0.0.1:5001")
    print("按 Ctrl+C 停止服务")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=5001)


