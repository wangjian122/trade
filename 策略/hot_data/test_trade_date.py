"""
测试交易日判断逻辑
"""
import akshare as ak
from datetime import datetime, timedelta

def test_trade_date():
    """测试交易日判断"""
    try:
        # 获取交易日历
        df = ak.tool_trade_date_hist_sina()
        print("=" * 80)
        print("最近10个交易日：")
        print("=" * 80)
        
        # 转换日期格式
        df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y%m%d')
        trade_dates = sorted(df['trade_date'].tolist(), reverse=True)[:10]
        
        for i, date in enumerate(trade_dates, 1):
            formatted = datetime.strptime(date, '%Y%m%d').strftime('%Y-%m-%d (%A)')
            print(f"{i}. {formatted}")
        
        # 判断今天
        today = datetime.now().strftime('%Y%m%d')
        print(f"\n{'=' * 80}")
        print(f"今天: {datetime.now().strftime('%Y-%m-%d (%A)')}")
        print(f"{'=' * 80}")
        
        # 查找最近交易日
        all_dates = sorted(df['trade_date'].tolist(), reverse=True)
        for trade_date in all_dates:
            if trade_date <= today:
                result = datetime.strptime(trade_date, '%Y%m%d').strftime('%Y-%m-%d (%A)')
                print(f"最近交易日: {result}")
                
                if trade_date == today:
                    print("✅ 今天是交易日")
                else:
                    print(f"⚠️ 今天不是交易日，使用最近交易日: {result}")
                break
        
        print(f"{'=' * 80}\n")
        
    except Exception as e:
        print(f"测试失败: {e}")

if __name__ == "__main__":
    import pandas as pd
    test_trade_date()

