# import akshare as ak
# test = ak.tool_trade_date_hist_sina()
# print(test)
import akshare as ak
stock_board_concept_name_em_df = ak.stock_board_concept_name_em()
print(stock_board_concept_name_em_df)
# stock_board_concept_name_em_df = ak.stock_board_concept_name_ths()
# print(stock_board_concept_name_em_df)
# print(stock_board_concept_name_em_df["商业航天"])

# stock_board_concept_info_ths_df = ak.stock_board_concept_info_ths(symbol="商业航天")
# print(stock_board_concept_info_ths_df)
# stock_board_concept_index_ths_df = ak.stock_board_concept_index_ths(symbol="商业航天", start_date="20260101", end_date="20260126")
# print(stock_board_concept_index_ths_df)
# stock_board_concept_index_ths_df = ak.stock_board_concept_index_ths(symbol="商业航天", start_date="20200101", end_date="20270321")
# print(stock_board_concept_index_ths_df)
# df = ak.stock_board_concept_cons_ths(symbol="阿里巴巴概念")
# print(df)


# import akshare as ak
#
# print(ak.__version__)
# ali = ak.stocl_board_concept_hist_ths(symbol="301558",period="daily",start_date="20250101",end_date="20250131")
# print(ali)