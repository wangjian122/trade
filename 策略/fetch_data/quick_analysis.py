"""
简化版：分析消闲派交易记录
"""
import pandas as pd
import sys
import os

# 设置路径
base_path = r'E:\每日纪要\策略\fetch_data'
os.chdir(base_path)

# 查找文件
import glob
excel_files = glob.glob('消闲派_*.xlsx')

if not excel_files:
    print("未找到Excel文件")
    sys.exit(1)

excel_file = sorted(excel_files, key=os.path.getmtime, reverse=True)[0]
print(f"分析文件: {excel_file}\n")

# 读取数据
df = pd.read_excel(excel_file)

print(f"总记录数: {len(df)}")
print(f"\n数据列:\n{list(df.columns)}")

# 显示前10条数据
print(f"\n前10条数据:")
print(df.head(10).to_string())

# 股票统计
if '股票代码' in df.columns:
    print(f"\n\n股票操作统计:")
    counts = df['股票代码'].value_counts()
    print(f"涉及股票数: {len(counts)}")
    print(f"\nTop 20:")
    for i, (code, count) in enumerate(counts.head(20).items(), 1):
        name = df[df['股票代码']==code]['股票名称'].iloc[0]
        print(f"{i:2d}. {code} {name:<10s} {count:3d}次")
























