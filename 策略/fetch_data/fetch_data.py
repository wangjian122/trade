import akshare as ak
import pandas as pd
from datetime import datetime
import os

# # stock_lhb_jgzz_sina_df = ak.stock_lhb_jgzz_sina(symbol="国泰海通证券股份有限公司宜昌沿江大道证券营业部",choice = "")
# stock_lhb_jgzz_sina_df = ak.stock_lhb_jgzz_sina(symbol="国泰海通证券股份有限公司宜昌沿江大道证券营业部",choice = "")
# print(stock_lhb_jgzz_sina_df)


# stock_lhb_hyyyb_em_df = ak.stock_lhb_hyyyb_em(start_date="20260101", end_date="20260110")
# timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
# filename = f'龙虎榜数据_{timestamp}.xlsx'
# stock_lhb_hyyyb_em_df.to_excel(filename, index=False, engine='openpyxl')
# print(f"\n✓ 数据已保存到: {os.path.abspath(filename)}")


stock_lhb_yyb_detail_em_df = ak.stock_lhb_yyb_detail_em(symbol="10026729")
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
filename = f'消闲派_{timestamp}.xlsx'
stock_lhb_yyb_detail_em_df.to_excel(filename, index=False, engine='openpyxl')
print(f"\n✓ 数据已保存到: {os.path.abspath(filename)}")


stock_lhb_yyb_detail_em_df2 = ak.stock_lhb_yyb_detail_em(symbol="10030463")
filename2 = f'陈小群_{timestamp}.xlsx'
stock_lhb_yyb_detail_em_df2.to_excel(filename2, index=False, engine='openpyxl')
print(f"\n✓ 数据已保存到: {os.path.abspath(filename)}")

# stock_lhb_hyyyb_em_df = ak.stock_lhb_hyyyb_em(start_date="20260101", end_date="20260110")
# print(stock_lhb_hyyyb_em_df)