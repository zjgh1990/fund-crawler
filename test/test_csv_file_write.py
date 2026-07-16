import csv
import pandas as pd # 导入 pandas 库，并简写为 pd


# temp_nav 是从某个数据源（如API或文件）获取的列表数据
temp_nav = [{'date': '2024-01-02', 'nav': 1.1}, {'date': '2024-01-01', 'nav': 1.3}, {'date': '2024-01-03', 'nav': 1.5}, {'date': '2024-01-04', 'nav': 1.3}, {'date': '2024-01-05', 'nav': 1.2}]

# 正确的用法是使用 pandas 的 DataFrame
df = pd.DataFrame(temp_nav) # 将数据列表转换为 DataFrame 表格


# 假设df为我们要存储的DataFrame
with open('fund_data.csv', 'w', newline='', encoding='utf-8') as csvfile:
    writer = csv.writer(csvfile)
    # 写入列名
    writer.writerow(df.columns)
    # 写入数据
    for index, row in df.iterrows():
        writer.writerow(row)
