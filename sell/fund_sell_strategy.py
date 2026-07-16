# 基金自动卖出决策系统（模拟版）
# 适用平台：天天基金（公开净值接口） | 适用场景：A股基金定投/持有型投资
# 功能：基于动态止盈策略（收益20% + 回撤5%）触发卖出提醒，不涉及真实交易

import requests
import NumberFormat
import json
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta


def get_fund_nav(fund_code):
    """
    从天天基金获取基金最新净值
    :param fund_code: 基v金代码，如 '000001'
    :return: 当前净值、净值日期
    """
    # url = f"http://fund.eastmoney.com/pingzhongdata/{fund_code}.js"
    url = f"http://fundgz.1234567.com.cn/js/{fund_code}.js"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'

        # 解析返回的JSONP数据
        if response.text:
            # 去除jsonp回调函数
            json_str = response.text.replace('jsonpgz(', '').replace(');', '')
            data = json.loads(json_str)

            # 获取净值信息
            nav = float(data.get('dwjz', 0))  # 单位净值
            nav_date = data.get('jzrq', '')  # 净值日期
            return nav, nav_date
        else:
            raise ValueError("未找到净值数据")

        # 提取最新净值：'datas': [['2026-04-22', '1.1390', ...]]
        # nav_match = re.search(r"'datas':\s*$.*?$\s*,", res.text)
        # if nav_match:
        #     nav_data = eval(nav_match.group(0).replace("'datas':", "").rstrip(','))
        #     latest = nav_data[-1]  # 最新一条
        #     nav_date = latest
        #     nav = float(latest)
        #     return nav, nav_date
        # else:
        #     raise ValueError("未找到净值数据")
    except Exception as e:
        print(f"获取净值失败：{e}")
        return None, None


def dynamic_sell_strategy(current_profit, current_drawdown_from_max, profit_threshold=0.20, drawdown_threshold=0.05):
    """
    动态止盈策略（回撤止盈法 或 最大回撤触发法）：收益达标后锁定利润，回撤超阈值即卖出，
    策略逻辑:
    1. 先设定收益目标（比如：收益阀值为20%）和 回撤阀值（比如：5%）
    2. 获取当前基金净值
    3. 计算当前收益率
    4. 计算当前最大回撤（从收益最高点到当前的回撤）
    5. 如果收益率达到止盈阈值，并不立即卖出，而是启动回撤监控
    6. 监控当前最大回撤超过回撤阈值时，触发卖出建议
    :param current_profit: 当前收益/回报
    :param drawdown_from_peak: 当前回撤（从最高点回落值）
    :param profit_threshold: 止盈阈值（默认20%）
    :param drawdown_threshold: 回撤阈值（默认5%）
    :return: 是否建议卖出，原因
    """
    # 情况1: 当前收益已经达标，并且回撤超过阈值（跌过阀值），此时应该卖掉
    if current_profit >= profit_threshold and current_drawdown_from_max >= drawdown_threshold:
        # 比如某基金昨天的收益就达到28%，今天跌到22%，此时收益仍然达到止盈阈值，但是跌得有点多，回撤为6%，超过回撤阀值，此时应该卖出
        return True, f"收益达标({current_profit:.2%})，并且回撤超过阈值({current_drawdown_from_max:.2%})"
    # 情况2: 当前收益已经达标，但是回撤还未超过阀值（还没跌过阀值），继续持有
    elif current_profit >= profit_threshold:
        # 比如某基金昨天的收益就达到28%，今天跌到25%，此时收益仍然在止盈阀值，回撤为2%，没有超过回撤阀值，继续持有，趁机再吃一波市场红利）
        return False, f"收益达标({current_profit:.2%})，但是当前回撤({current_drawdown_from_max:.2%})还未到达回撤阀值（建议继续持有，同时监控回撤走向）"
    # 情况3：当前收益未达标，并且回撤还超过阈值，继续持有
    elif current_drawdown_from_max >= drawdown_threshold:
        # 比如某基金昨天的收益为15%，今天跌到9%，跌得有点多，此时回撤为6%，超过回撤阀值，继续持有，等待收益达标）
        return False, f"收益未达标({current_profit:.2%})，并且当前回撤({current_drawdown_from_max:.2%})已超过回撤阀值（建议继续持有，等待收益达标，同时还要监控回撤走向，收益迟迟不达标要注意及时止损）"
    else:
        # 情况4：当前收益未达标，但是回撤还未超过阈值，继续持有
        # 比如某基金昨天的收益为15%，今天跌到12%，跌了3%，此时回撤为3%，没有超过回撤阀值，继续持有，等待收益达标）
        return False, f"未达卖出条件：当前收益{current_profit:.2%}，回撤{current_drawdown_from_max:.2%}"


# 面向对象写法 test_fund_mointor.py
def main_bak():
    print("=== 基金自动卖出提醒系统 ===")

    # fund_code = input("请输入基金代码（如 000001）：").strip()
    # buy_nav = float(input("请输入买入价格（如 1.5000）："))
    # profit_threshold = float(input("请输入止盈阈值（默认20%，可留空）：") or 20) / 100
    # drawdown_threshold = float(input("请输入回撤阈值（默认5%，可留空）：") or 5) / 100

    # 示例参数
    fund_code = '002692'  # 基金代码示例（富国创新科技混合）
    buy_nav = 3.2490  # 买入价格示例, 2026-04-15 22:00:00买入，净值是2026-04-16的
    profit_threshold = 0.20  # 止盈阈值20%
    drawdown_threshold = 0.05  # 回撤阈值5%


    print("\n正在获取基金数据...")
    current_nav, nav_date = get_fund_nav(fund_code)
    if not current_nav:
        print("❌ 数据获取失败，请检查基金代码或网络连接。")
        return

    # 计算当前收益/回报
    current_profit = (current_nav - buy_nav) / buy_nav if buy_nav > 0 else 0
    current_profit = NumberFormat.format_two_scale_of_float(current_profit)

    # 获取历史最高净值, 用于计算回撤（这里假设从最高点到当前点的回撤，实际应用中需要历史净值数据）
    peak_nav = 4.4760

    # 计算当前回撤（计算从最高点到当前净值的回撤，如果peak_nav大于0，则返回计算结果，否则直接返回0）
    current_drawdown_from_peak = (peak_nav - current_nav) / peak_nav if peak_nav > 0 else 0
    current_drawdown_from_peak = NumberFormat.format_two_scale_of_float(current_drawdown_from_peak)

    sell_suggestion, reason = dynamic_sell_strategy(current_profit, current_drawdown_from_peak, profit_threshold, drawdown_threshold)

    print(f"\n📊 基金代码：{fund_code}")
    print(f"💰 买入价格：{buy_nav:.4f}")
    print(f"📈 当前净值：{current_nav:.4f}（{nav_date}）")
    print(f"🎯 收益率：{current_profit:.2%}")
    print(f"🔝 历史高点：{peak_nav:.4f}")
    print(f"📉 当前回撤：{current_drawdown_from_peak:.2%}")
    print(f"✅ 止盈阈值：{profit_threshold:.1%} | 回撤阈值：{drawdown_threshold:.1%}")
    print(f"🔔 卖出建议：{'✅ 建议卖出' if sell_suggestion else '❌ 暂不建议卖出'}")
    print(f"📌 原因：{reason}")
    print(f"⏰ 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


# 面向对象写法 test_fund_mointor.py
def main():
    print("=== 基金自动卖出提醒系统 ===")


    # 1. 准备数据：使用字典列表格式
    with open('fund_config.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 2. 转换为 DataFrame
    df_config = pd.DataFrame(data)

    # 3. 读取和使用
    # 比如：遍历每一行配置，进行回测
    for index, row in df_config.iterrows():
        fund_code = row['fund_code']
        fund_name = row['fund_name']
        buy_time = row['buy_time']

        # 1. 将字符串转换为 datetime 对象
        # %Y-%m-%d %H:%M:%S 对应 年-月-日 时:分:秒
        dt_obj = datetime.strptime(buy_time, '%Y-%m-%d %H:%M:%S')

        # 2. 判断是否在下午3点（15:00）之后
        # dt_obj.hour 会返回 0-23 的整数，18点即返回 18
        if dt_obj.hour >= 15:
            # 3. 如果是，时间加一天
            dt_obj = dt_obj + timedelta(days=1)

        buy_date = dt_obj.strftime('%Y-%m-%d')

        profit_threshold = row['profit_threshold']
        drawdown_threshold = row['drawdown_threshold']

        print(f"\n正在获取基金【{fund_name}】的历史净值数据...")
        # 获取买入日期的基金净值、从买入日期到当前日期的最大净值，以及当前净值？？
        fund_df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势", period="今年来")
        # 数据清洗, 确保数据格式正确
        fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
        fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'], errors='coerce')

        # 删除无效数据
        fund_df = fund_df.dropna(subset=['单位净值'])
        if fund_df.empty:
            raise ValueError(f"基金代码 {fund_code} 无有效净值数据")

        # 按日期排序，确保时间线正确
        fund_df = fund_df.sort_values('净值日期')

        # 筛选指定日期之后的数据
        target_fund_df = fund_df[fund_df['净值日期'] >= buy_date]

        # 获取 fund_df 表格中，“单位净值”这一列的第一个数值（即最早日期的单位净值）
        buy_nav = target_fund_df['单位净值'].iloc[0]

        # 获取 fund_df 表格中，“单位净值”这一列的最后一个数值（即最新日期的单位净值-最新净值）
        current_nav = target_fund_df['单位净值'].iloc[-1]
        current_nav_date = target_fund_df['净值日期'].iloc[-1]

        # 计算当前收益/回报
        current_profit = (current_nav - buy_nav) / buy_nav if buy_nav > 0 else 0
        current_profit = NumberFormat.format_two_scale_of_float(current_profit)

        # 查找历史最高单位净值及其对应的日期
        # max_nav_row = target_fund_df.loc[target_fund_df['单位净值'].idxmax()]
        # max_nav = max_nav_row['单位净值']
        # max_date = max_nav_row['净值日期'].strftime('%Y-%m-%d')

        # 获取持仓期间的最大净值
        max_nav_in_period = target_fund_df['单位净值'].max()

        # 计算持仓期间的最大回撤（计算从最高点到当前净值的回撤，如果peak_nav大于0，则返回计算结果，否则直接返回0）
        current_drawdown_from_max = (max_nav_in_period - current_nav) / max_nav_in_period if max_nav_in_period > 0 else 0
        current_drawdown_from_max = NumberFormat.format_two_scale_of_float(current_drawdown_from_max)

        sell_suggestion, reason = dynamic_sell_strategy(current_profit, current_drawdown_from_max, profit_threshold, drawdown_threshold)

        print(f"\n📊 基金代码：{fund_code}")
        print(f"📊 基金名称：{fund_name}")
        print(f"💰 买入价格：{buy_nav:.4f}（{buy_date}）")
        print(f"📈 当前净值：{current_nav:.4f}（{current_nav_date}）")
        print(f"🎯 收益率：{current_profit:.2%}")
        print(f"🔝 持仓期间的最高点：{max_nav_in_period:.4f}")
        print(f"📉 当前回撤：{current_drawdown_from_max:.2%}")
        print(f"✅ 止盈阈值：{profit_threshold:.1%} | 回撤阈值：{drawdown_threshold:.1%}")
        print(f"🔔 卖出建议：{'✅ 建议卖出' if sell_suggestion else '❌ 暂不建议卖出'}")
        print(f"📌 原因：{reason}")
        print(f"⏰ 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")



if __name__ == "__main__":
    main()
