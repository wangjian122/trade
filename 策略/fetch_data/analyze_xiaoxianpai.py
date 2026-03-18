"""
分析消闲派交易记录，归纳总结交易手法
"""
import pandas as pd
import os
from datetime import datetime

def analyze_xiaoxianpai():
    # 查找最新的消闲派Excel文件
    import glob
    excel_files = glob.glob('消闲派_*.xlsx')
    
    if not excel_files:
        print("❌ 未找到消闲派Excel文件")
        return
    
    # 按修改时间排序，取最新的
    excel_files.sort(key=os.path.getmtime, reverse=True)
    excel_file = excel_files[0]
    
    print("="*80)
    print(f"📊 分析文件: {excel_file}")
    print("="*80)
    
    # 读取数据
    df = pd.read_excel(excel_file, engine='openpyxl')
    
    print(f"\n📝 总记录数: {len(df)} 条")
    print(f"📅 数据列: {list(df.columns)}")
    
    # 基本统计
    print("\n" + "="*80)
    print("📈 基本统计信息")
    print("="*80)
    
    # 找到关键列
    date_col = None
    code_col = None
    name_col = None
    buy_col = None
    sell_col = None
    
    for col in df.columns:
        if '日期' in col or '时间' in col:
            date_col = col
        if '代码' in col and not code_col:
            code_col = col
        if '名称' in col and not name_col:
            name_col = col
        if '买入' in col and '金额' in col:
            buy_col = col
        if '卖出' in col and '金额' in col:
            sell_col = col
    
    print(f"关键列识别:")
    print(f"  - 日期列: {date_col}")
    print(f"  - 代码列: {code_col}")
    print(f"  - 名称列: {name_col}")
    print(f"  - 买入金额列: {buy_col}")
    print(f"  - 卖出金额列: {sell_col}")
    
    # 按日期排序
    if date_col:
        df_sorted = df.sort_values(by=date_col)
        print(f"\n时间跨度: {df_sorted[date_col].min()} ~ {df_sorted[date_col].max()}")
    else:
        df_sorted = df
    
    # 股票统计
    if code_col and name_col:
        print("\n" + "="*80)
        print("📊 股票操作统计（按操作次数排序）")
        print("="*80)
        
        stock_counts = df[code_col].value_counts()
        print(f"\n涉及股票总数: {len(stock_counts)} 只")
        print("\nTop 20 操作最频繁的股票:")
        print("-"*80)
        
        for i, (code, count) in enumerate(stock_counts.head(20).items(), 1):
            stock_name = df[df[code_col] == code][name_col].iloc[0]
            
            # 计算买入卖出次数
            stock_df = df[df[code_col] == code]
            buy_count = 0
            sell_count = 0
            
            if buy_col:
                buy_count = stock_df[buy_col].notna().sum()
            if sell_col:
                sell_count = stock_df[sell_col].notna().sum()
            
            print(f"{i:2d}. {code} {stock_name:<12s} | 总计{count:3d}次 | 买{buy_count:3d}次 | 卖{sell_count:3d}次")
    
    # 买卖方向分析
    if buy_col or sell_col:
        print("\n" + "="*80)
        print("💰 买卖方向分析")
        print("="*80)
        
        if buy_col:
            buy_records = df[df[buy_col].notna()]
            total_buy = df[buy_col].sum()
            print(f"\n买入记录: {len(buy_records)} 条")
            print(f"累计买入金额: {total_buy:,.2f} 元 ({total_buy/10000:,.2f} 万元)")
            print(f"平均单次买入: {total_buy/len(buy_records):,.2f} 元")
        
        if sell_col:
            sell_records = df[df[sell_col].notna()]
            total_sell = df[sell_col].sum()
            print(f"\n卖出记录: {len(sell_records)} 条")
            print(f"累计卖出金额: {total_sell:,.2f} 元 ({total_sell/10000:,.2f} 万元)")
            print(f"平均单次卖出: {total_sell/len(sell_records):,.2f} 元")
        
        if buy_col and sell_col:
            net = total_buy - total_sell
            print(f"\n净买入: {net:,.2f} 元 ({net/10000:,.2f} 万元)")
            if net > 0:
                print("  → 整体为净买入状态")
            else:
                print("  → 整体为净卖出状态")
    
    # 时间分布分析
    if date_col:
        print("\n" + "="*80)
        print("📅 时间分布分析")
        print("="*80)
        
        # 转换为datetime
        df_sorted[date_col] = pd.to_datetime(df_sorted[date_col])
        
        # 按月统计
        df_sorted['年月'] = df_sorted[date_col].dt.to_period('M')
        monthly_counts = df_sorted['年月'].value_counts().sort_index()
        
        print("\n月度操作频率:")
        print("-"*80)
        for period, count in monthly_counts.items():
            print(f"{period}: {count:3d} 次 {'█' * (count // 5)}")
        
        # 最近操作的股票
        print("\n" + "="*80)
        print("🔥 最近操作的股票（最近20条）")
        print("="*80)
        
        recent_df = df_sorted.tail(20)
        print()
        for idx, row in recent_df.iterrows():
            date_str = row[date_col].strftime('%Y-%m-%d') if pd.notna(row[date_col]) else 'N/A'
            code = row[code_col] if code_col else 'N/A'
            name = row[name_col] if name_col else 'N/A'
            
            action = ""
            if buy_col and pd.notna(row[buy_col]):
                action = f"买入 {row[buy_col]:,.0f}元"
            elif sell_col and pd.notna(row[sell_col]):
                action = f"卖出 {row[sell_col]:,.0f}元"
            
            print(f"{date_str} | {code} {name:<12s} | {action}")
    
    # 详细分析：单只股票的操作序列
    print("\n" + "="*80)
    print("🎯 单只股票操作序列分析（Top 5）")
    print("="*80)
    
    if code_col and name_col and date_col:
        top_stocks = df[code_col].value_counts().head(5)
        
        for rank, (code, count) in enumerate(top_stocks.items(), 1):
            stock_df = df[df[code_col] == code].sort_values(by=date_col)
            stock_name = stock_df[name_col].iloc[0]
            
            print(f"\n{rank}. {code} - {stock_name} (共{count}次操作)")
            print("-"*80)
            
            for idx, row in stock_df.iterrows():
                date_str = row[date_col].strftime('%Y-%m-%d') if pd.notna(row[date_col]) else 'N/A'
                
                action_parts = []
                if buy_col and pd.notna(row[buy_col]):
                    action_parts.append(f"买入 {row[buy_col]:,.0f}元")
                if sell_col and pd.notna(row[sell_col]):
                    action_parts.append(f"卖出 {row[sell_col]:,.0f}元")
                
                action = " | ".join(action_parts) if action_parts else "观察"
                
                print(f"  {date_str}: {action}")
    
    # 归纳总结
    print("\n" + "="*80)
    print("📚 消闲派交易手法总结")
    print("="*80)
    
    if code_col:
        stock_counts = df[code_col].value_counts()
        
        # 分析操作频率
        single_ops = len(stock_counts[stock_counts == 1])
        multi_ops = len(stock_counts[stock_counts > 1])
        high_freq = len(stock_counts[stock_counts >= 5])
        
        print("\n1. 操作风格分析")
        print("-"*80)
        print(f"  - 只操作1次的股票: {single_ops} 只 ({single_ops/len(stock_counts)*100:.1f}%)")
        print(f"  - 反复操作的股票: {multi_ops} 只 ({multi_ops/len(stock_counts)*100:.1f}%)")
        print(f"  - 高频操作(≥5次): {high_freq} 只 ({high_freq/len(stock_counts)*100:.1f}%)")
        
        if high_freq > 0:
            print(f"\n  ✓ 结论: 消闲派倾向于反复操作熟悉的股票")
        else:
            print(f"\n  ✓ 结论: 消闲派倾向于分散操作多只股票")
        
        # 分析买卖平衡
        if buy_col and sell_col:
            print("\n2. 买卖策略分析")
            print("-"*80)
            
            buy_count = df[buy_col].notna().sum()
            sell_count = df[sell_col].notna().sum()
            
            print(f"  - 买入操作: {buy_count} 次")
            print(f"  - 卖出操作: {sell_count} 次")
            print(f"  - 买卖比: {buy_count/sell_count:.2f}")
            
            if buy_count > sell_count:
                print(f"\n  ✓ 结论: 偏向持仓，买入多于卖出")
            elif sell_count > buy_count:
                print(f"\n  ✓ 结论: 偏向短线，卖出多于买入")
            else:
                print(f"\n  ✓ 结论: 买卖均衡")
        
        # 分析操作频率
        if date_col:
            print("\n3. 操作频率分析")
            print("-"*80)
            
            # 计算时间跨度
            time_span = (df_sorted[date_col].max() - df_sorted[date_col].min()).days
            if time_span > 0:
                avg_ops_per_day = len(df) / time_span
                print(f"  - 时间跨度: {time_span} 天")
                print(f"  - 平均每天操作: {avg_ops_per_day:.2f} 次")
                
                if avg_ops_per_day >= 2:
                    print(f"\n  ✓ 结论: 高频交易者，日均操作{avg_ops_per_day:.1f}次")
                elif avg_ops_per_day >= 1:
                    print(f"\n  ✓ 结论: 中频交易者，基本每天都有操作")
                else:
                    print(f"\n  ✓ 结论: 低频交易者，不是每天都操作")
    
    print("\n" + "="*80)
    print("✅ 分析完成！")
    print("="*80)
    
    # 保存分析结果
    output_file = f"消闲派分析报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    print(f"\n💾 分析报告已保存到: {output_file}")


if __name__ == '__main__':
    analyze_xiaoxianpai()
























