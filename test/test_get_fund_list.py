import pandas as pd
import requests
import re


# 获取所有基金名称列表
def get_fund_list():
    '''
    Returns
    -------
    fund_list : DataFrame
        所有基金列表.
    '''
    # list_url = "http://fund.eastmoney.com/js/jjjz_gs.js" # 这个是获取所有基金公司的名称列表
    list_url = "http://fund.eastmoney.com/js/fundcode_search.js"
    org_content = requests.get(list_url)  # 向网站发起请求
    temp_list = org_content.text  # 获取请求结构，即我们在浏览器中观看到的文本数据
    temp_list = re.findall(r"\[.+\]", temp_list)[0]  # 运用正则表达式提取所需数据
    temp_list = eval(temp_list)  # 因为该文本是list格式，所有要用eval函数
    fund_list = pd.DataFrame(temp_list)  # 转化为dataframe格式
    fund_list.rename(columns={0: "基金代码", 1: "拼音简称", 2: "基金名称", 3: "基金类型", 4: "拼音全称"}, inplace=True)  # 重新命名列名
    fund_list = fund_list.set_index("基金代码")  # 设置基金代码作为索引
    return fund_list

fund_info = get_fund_list()
print(type(fund_info))
print(fund_info.head())

# def main():
#     history_fund_info('002692')
#
#
# if __name__ == "__main__":
#     main()
