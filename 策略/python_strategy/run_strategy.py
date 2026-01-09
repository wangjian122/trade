import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class VolumeBreakoutStrategy:
    def __init__(self, excel_path):
        self.excel_path = excel_path
        self.data = None
        self.trade_log = []  # 记录所有交易
        self.performance = {}

    def load_and_preprocess_data(self):
        """加载并预处理15分钟K线数据"""
        self.data = pd.read_csv(self.excel_path)
        # 假设数据包含datetime, open, high, low, close, volume等列
        self.data['datetime'] = pd.to_datetime(self.data['datetime'])
        self.data.set_index('datetime', inplace=True)
        self.data.sort_index(inplace=True)

        # 计算20周期成交量均线
        self.data['volume_ma'] = self.data['volume'].rolling(window=20).mean()
        # 计算量比
        self.data['volume_ratio'] = self.data['volume'] / self.data['volume_ma']
        # 【新增】为每一行数据标记其所在的交易日期（用于T+1判断）
        self.data['trade_date'] = self.data.index.date

    def apply_t1_rule(self, buy_date):
        """
        应用T+1规则，找到买入日期后下一个可卖出的交易日。
        简化处理：这里假设数据是连续的，直接取后一天的日期。
        在实际应用中，需要对接交易日历。
        """
        # 找到买入日期在数据中的位置
        date_index = np.where(self.data['trade_date'].values == buy_date)[0]
        if len(date_index) > 0:
            current_idx = date_index[0]
            # 取下一个交易日（下一个索引）的日期
            if current_idx + 1 < len(self.data):
                next_trade_date = self.data['trade_date'].iloc[current_idx + 1]
                return next_trade_date
        return None

    def run_strategy(self, volume_multiple=2.0):
        """执行爆量交易策略"""
        if self.data is None:
            self.load_and_preprocess_data()

        position = 0  # 持仓状态：0空仓，1持仓
        entry_price = 0  # 买入价格
        entry_volume = 0  # 爆量K线的成交量
        entry_date = None  # 买入日期
        earliest_sell_date = None  # 【新增】最早可卖出日期(T+1)

        for i in range(1, len(self.data)):
            current_bar = self.data.iloc[i]
            prev_bar = self.data.iloc[i-1]

            # 条件1：检测爆量（前一根K线量比大于阈值）
            if position == 0 and prev_bar['volume_ratio'] > volume_multiple:
                # 满足买入条件
                position = 1
                entry_price = current_bar['open']  # 以当前K线开盘价买入
                entry_volume = prev_bar['volume']
                entry_date = prev_bar.name.date()
                # 【新增】应用T+1规则，计算最早可卖出日期
                earliest_sell_date = self.apply_t1_rule(entry_date)

                self.trade_log.append({
                    'type': '买入',
                    'datetime': current_bar.name,
                    'price': entry_price,
                    'reason': f'前一根K线爆量，量比{prev_bar["volume_ratio"]:.2f}'
                })
                continue

            # 条件2：持仓时的卖出判断
            if position == 1:
                # 【修改】卖出前检查T+1规则：当前日期必须晚于或等于最早可卖出日期
                current_date = current_bar.name.date()
                if earliest_sell_date is not None and current_date < earliest_sell_date:
                    continue  # 未到T+1日，不能卖出，跳过本次判断

                sell_signal = False
                reason = ''

                # 卖出条件A：跌破买入那根爆量K线的开盘价（用entry_price）
                if current_bar['low'] < entry_price:
                    sell_signal = True
                    reason = f'跌破爆量K线开盘价{entry_price}'

                # 卖出条件B：再次出现成交量低于爆量K线成交量的情况
                elif current_bar['volume'] < entry_volume:
                    sell_signal = True
                    reason = f'成交量{current_bar["volume"]:.0f}低于爆量{entry_volume:.0f}'

                if sell_signal:
                    sell_price = current_bar['close']  # 以收盘价卖出
                    position = 0

                    self.trade_log.append({
                        'type': '卖出',
                        'datetime': current_bar.name,
                        'price': sell_price,
                        'reason': reason
                    })

    def calculate_performance(self, initial_capital=100000):
        """计算策略表现"""
        if not self.trade_log:
            print("没有交易记录")
            return

        trades_df = pd.DataFrame(self.trade_log)
        # 计算每次交易的盈亏
        trade_pairs = []
        for i in range(0, len(trades_df)-1, 2):
            buy_trade = trades_df.iloc[i]
            sell_trade = trades_df.iloc[i+1]
            pct_change = (sell_trade['price'] - buy_trade['price']) / buy_trade['price']
            trade_pairs.append({
                '买入时间': buy_trade['datetime'],
                '卖出时间': sell_trade['datetime'],
                '买入价': buy_trade['price'],
                '卖出价': sell_trade['price'],
                '盈亏比例': pct_change,
                '卖出原因': sell_trade['reason']
            })

        if trade_pairs:
            results_df = pd.DataFrame(trade_pairs)
            win_rate = (results_df['盈亏比例'] > 0).mean()
            total_return = (results_df['盈亏比例'] + 1).prod() - 1
            final_capital = initial_capital * (1 + total_return)

            self.performance = {
                '交易次数': len(results_df),
                '胜率': win_rate,
                '总收益率': total_return,
                '最终资金': final_capital,
                '交易明细': results_df
            }

            print(f"策略表现汇总:")
            print(f"总交易次数: {self.performance['交易次数']}")
            print(f"胜率: {self.performance['胜率']:.2%}")
            print(f"总收益率: {self.performance['总收益率']:.2%}")
            print(f"初始资金: {initial_capital:,.2f}元")
            print(f"最终资金: {self.performance['最终资金']:,.2f}元")

            return self.performance
        return None

    def plot_results(self):
        """可视化策略结果"""
        if self.performance.get('交易明细') is None:
            return

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

        # 绘制股价和买卖点
        ax1.plot(self.data.index, self.data['close'], label='收盘价', alpha=0.7)
        trades = self.performance['交易明细']
        buy_dates = trades['买入时间']
        sell_dates = trades['卖出时间']
        buy_prices = trades['买入价']
        sell_prices = trades['卖出价']

        ax1.scatter(buy_dates, buy_prices, color='green', marker='^', s=100, label='买入')
        ax1.scatter(sell_dates, sell_prices, color='red', marker='v', s=100, label='卖出')
        ax1.set_title('交易信号')
        ax1.set_ylabel('价格')
        ax1.legend()
        ax1.grid(True)

        # 绘制成交量
        ax2.bar(self.data.index, self.data['volume'], alpha=0.5, label='成交量')
        ax2.plot(self.data.index, self.data['volume_ma'], color='orange', label='20周期均量')
        ax2.set_title('成交量分析')
        ax2.set_ylabel('成交量')
        ax2.legend()
        ax2.grid(True)

        plt.tight_layout()
        plt.show()

# 使用示例
if __name__ == "__main__":
    # 初始化策略
    strategy = VolumeBreakoutStrategy("D:\\history_A_stock_k_15_data.csv")  # 替换为您的文件路径

    # 运行策略
    strategy.run_strategy(volume_multiple=2.0)

    # 计算表现
    performance = strategy.calculate_performance(initial_capital=100000)

    # 显示交易明细
    if performance is not None:
        print("\n交易明细:")
        print(performance['交易明细'])

    # 可视化结果
    strategy.plot_results()