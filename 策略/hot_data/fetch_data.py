# 接口: stock_board_concept_spot_em 获取概念成分股
# symbol="融资融券"; 支持传入板块代码比如：BK0655，可以通过调用 ak.stock_board_concept_name_em() 查看东方财富-概念板块的所有行业名称
# 获取概念板块行情
# df = ak.stock_board_concept_name_em()

# # 按涨跌幅降序排列，取前10
# df_sorted = df.sort_values(by='涨跌幅', ascending=False).head(10)

import akshare as ak

stock_board_concept_cons_em_df = ak.stock_board_concept_cons_em(symbol="融资融券")
print(stock_board_concept_cons_em_df)
# print(stock_board_concept_cons_em_df['涨跌幅'])
# 按照涨跌幅从高到低排序
# stock_board_concept_cons_em_df_sorted = stock_board_concept_cons_em_df.sort_values(by='涨跌幅', ascending=False)
# print(stock_board_concept_cons_em_df_sorted)






