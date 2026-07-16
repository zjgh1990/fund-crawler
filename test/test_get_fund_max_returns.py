
# 基金历史最高收益率

import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def get_fund_history_returns(fund_code, holding_periods=[1, 3, 6, 12, 24, 36]):
    """
    获取基金的历史最高收益

    :param fund_code: 基金代码
    :param holding_periods: 持有周期列表（单位：月）
    :return: 包含各周期最高收益的字典
    """
    print(f"正在分析基金 {fund_code} 的历史收益...")

    try:
        # 获取基金历史净值数据
        fund_df = ak.fund_open_fund_info_em(symbol=fund_code)

        # 数据清洗
        fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
        fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'])
        # fund_df['累计净值'] = pd.to_numeric(fund_df['累计净值'])

        # 按日期排序
        fund_df = fund_df.sort_values('净值日期').reset_index(drop=True)

        # 计算结果存储
        results = {}

        for period in holding_periods:
            # 计算该持有周期下的最高收益
            max_return, best_buy_date, best_sell_date = calculate_max_return(
                fund_df, period
            )

            if max_return is not None:
                results[period] = {
                    'max_return': max_return,
                    'best_buy_date': best_buy_date,
                    'best_sell_date': best_sell_date,
                    'buy_nav': fund_df[fund_df['净值日期'] == best_buy_date]['单位净值'].values[0],
                    'sell_nav': fund_df[fund_df['净值日期'] == best_sell_date]['单位净值'].values[0]
                }

        # 打印结果
        print(f"\n{'=' * 60}")
        print(f"📊 基金代码: {fund_code}")
        print(f"📈 历史最高收益分析")
        print(f"{'=' * 60}")

        for period, data in results.items():
            print(f"持有{period}月: 最高收益 {data['max_return']:.2%}")
            print(f"  最佳买入: {data['best_buy_date'].strftime('%Y-%m-%d')} (净值: {data['buy_nav']:.4f})")
            print(f"  最佳卖出: {data['best_sell_date'].strftime('%Y-%m-%d')} (净值: {data['sell_nav']:.4f})")
            print()

        return results

    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
        return {}


def calculate_max_return(df, holding_months):
    """
    计算指定持有周期下的最高收益率

    :param df: 基金净值数据
    :param holding_months: 持有月数
    :return: (最高收益率, 最佳买入日期, 最佳卖出日期)
    """
    max_return = -float('inf')
    best_buy_date = None
    best_sell_date = None

    # 将持有月数转换为交易日（大约）
    trading_days = int(holding_months * 21)  # 每月约21个交易日

    # 遍历所有可能的买入点
    for i in range(len(df) - trading_days):
        buy_date = df.iloc[i]['净值日期']
        buy_nav = df.iloc[i]['单位净值']

        # 找到对应的卖出点
        sell_idx = i + trading_days
        if sell_idx < len(df):
            sell_date = df.iloc[sell_idx]['净值日期']
            sell_nav = df.iloc[sell_idx]['单位净值']

            # 计算收益率
            if buy_nav > 0:
                return_rate = (sell_nav - buy_nav) / buy_nav

                # 更新最高收益
                if return_rate > max_return:
                    max_return = return_rate
                    best_buy_date = buy_date
                    best_sell_date = sell_date

    return max_return, best_buy_date, best_sell_date


def get_fund_max_drawdown(fund_code):
    """
    计算基金的历史最大回撤
    """
    print(f"正在计算基金 {fund_code} 的最大回撤...")

    try:
        fund_df = ak.fund_open_fund_info_em(symbol=fund_code)
        fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
        fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'])
        fund_df = fund_df.sort_values('净值日期').reset_index(drop=True)

        # 计算最大回撤
        net_values = fund_df['单位净值'].values
        peaks = np.maximum.accumulate(net_values)
        drawdowns = (net_values - peaks) / peaks
        max_drawdown = drawdowns.min()

        # 找到最大回撤发生的时间
        max_dd_idx = np.argmin(drawdowns)
        max_dd_date = fund_df.iloc[max_dd_idx]['净值日期']

        # 找到回撤前的峰值日期
        peak_idx = np.argmax(net_values[:max_dd_idx + 1])
        peak_date = fund_df.iloc[peak_idx]['净值日期']

        print(f"\n{'=' * 40}")
        print(f"📉 最大回撤分析")
        print(f"最大回撤: {max_drawdown:.2%}")
        print(f"峰值日期: {peak_date.strftime('%Y-%m-%d')}")
        print(f"谷底日期: {max_dd_date.strftime('%Y-%m-%d')}")
        print(f"{'=' * 40}")

        return max_drawdown, peak_date, max_dd_date

    except Exception as e:
        print(f"❌ 计算最大回撤失败: {e}")
        return None, None, None


# 主程序
if __name__ == "__main__":
    # 设置基金代码
    fund_code = "002692"  # 你可以修改为其他基金代码

    # 获取历史最高收益
    returns = get_fund_history_returns(fund_code, holding_periods=[1, 3, 6, 12, 24, 36])

    # 计算最大回撤
    max_dd, peak_date, trough_date = get_fund_max_drawdown(fund_code)

    # 额外分析：计算年化收益率
    try:
        fund_df = ak.fund_open_fund_info_em(symbol=fund_code)
        fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
        fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'])
        fund_df = fund_df.sort_values('净值日期').reset_index(drop=True)

        if len(fund_df) > 1:
            first_date = fund_df.iloc[0]['净值日期']
            last_date = fund_df.iloc[-1]['净值日期']
            first_nav = fund_df.iloc[0]['单位净值']
            last_nav = fund_df.iloc[-1]['单位净值']

            # 计算总收益率
            total_return = (last_nav - first_nav) / first_nav

            # 计算年化收益率
            years = (last_date - first_date).days / 365.25
            annual_return = (1 + total_return) ** (1 / years) - 1

            print(f"\n{'=' * 40}")
            print(f"📈 长期收益分析")
            print(f"成立以来总收益: {total_return:.2%}")
            print(f"年化收益率: {annual_return:.2%}")
            print(f"成立时间: {first_date.strftime('%Y-%m-%d')}")
            print(f"最新日期: {last_date.strftime('%Y-%m-%d')}")
            print(f"{'=' * 40}")

    except Exception as e:
        print(f"❌ 长期收益分析失败: {e}")
