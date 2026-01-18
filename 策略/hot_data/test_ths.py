"""
测试同花顺概念接口
"""
import akshare as ak

print("=" * 80)
print("1. 获取同花顺概念板块列表")
print("=" * 80)
df_names = ak.stock_board_concept_name_ths()
print(df_names.head(20))
print(f"\n总共有 {len(df_names)} 个概念板块\n")

print("=" * 80)
print("2. 获取指定概念的成分股（以人工智能为例）")
print("=" * 80)
df_stocks = ak.stock_board_concept_cons_ths(symbol="人工智能")
print(df_stocks.head(10))
print(f"\n人工智能概念共有 {len(df_stocks)} 只成分股")

print("\n可用的概念板块示例：")
print(df_names['概念名称'].head(20).tolist())


