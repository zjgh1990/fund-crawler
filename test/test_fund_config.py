import json
import pandas as pd
from datetime import datetime, timedelta

# 1. 准备数据：使用字典列表格式
with open('fund_config.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 2. 转换为 DataFrame
df_config = pd.DataFrame(data)

# 3. 读取和使用
# 比如：遍历每一行配置，进行回测
for index, row in df_config.iterrows():
    fund_code = row['fund_code']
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

    # 查找历史最高单位净值及其对应的日期
    max_nav_row = target_fund_df.loc[target_fund_df['单位净值'].idxmax()]
    max_nav = max_nav_row['单位净值']
    max_date = max_nav_row['净值日期'].strftime('%Y-%m-%d')



