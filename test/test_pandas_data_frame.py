import pandas as pd # 导入 pandas 库，并简写为 pd

# temp_nav 是从某个数据源（如API或文件）获取的列表数据
temp_nav = [{'date': '2024-01-02', 'nav': 1.1}, {'date': '2024-01-01', 'nav': 1.3}, {'date': '2024-01-03', 'nav': 1.5}, {'date': '2024-01-04', 'nav': 1.3}, {'date': '2024-01-05', 'nav': 1.2}]

# 正确的用法是使用 pandas 的 DataFrame
fund_info_df = pd.DataFrame(temp_nav) # 将数据列表转换为 DataFrame 表格

# 现在可以对表格进行操作，例如查看前几行
print(fund_info_df.head())


# 按日期排序，确保时间线正确
fund_df = fund_info_df.sort_values('date')
print(fund_df.head())

# 筛选指定日期之后的数据
target_fund_df = fund_df[fund_df['date'] >= '2024-01-02']
print(target_fund_df.head())

# 获取 fund_df 表格中，“单位净值”这一列的第一个数值（即最早日期的单位净值）
buy_nav = target_fund_df['nav'].iloc[0]
print(buy_nav)

# 获取 fund_df 表格中，“单位净值”这一列的最后一个数值（即最新日期的单位净值-最新净值）
current_nav = target_fund_df['nav'].iloc[-1]
print(current_nav)

# 获取最大净值
max_nav = target_fund_df['nav'].max()
print(max_nav)