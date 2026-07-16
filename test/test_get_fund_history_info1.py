import pandas as pd
import requests
import json
import time
import re

# 历史基金净值获取
def history_fund_info(fundcode):
    '''
    Parameters
    ----------
    fundcode : str
        基金代码.

    Returns
    -------
    fund_nav : DataFrame
        返回基金的净值日期（date）、单位净值（nav）、累计净值(cumnav)、净值回报率(equityReturn)、每份派送金(unitMoney).
    '''
    fund_id = fundcode
    history_tmurl = "http://fund.eastmoney.com/pingzhongdata/" + fund_id + ".js?v=20160518155842"
    # ?v=20160518155842为时间戳，避免浏览器缓存
    org_content = requests.get(history_tmurl)  # 向网站发起请求
    fund_info = org_content.text  # 获取网站返回的文本，即我们在浏览器中看到的全部文本数据
    temp_nav = re.findall(r"Data_netWorthTrend\s\=\s(\[\{.+\}\]);\/\*累计净值走势\*\/", fund_info)[0]  # 运用正则表达式，提取单位净值
    temp_nav = json.loads(temp_nav)  # 将文本数据，转化为字典格式
    temp_nav = pd.DataFrame(temp_nav)  # 将字典转化为dataframe格式
    temp_nav.rename(columns={"x": "date", "y": "nav"}, inplace=True)  # 修改列名称，x修改为date，y修改为nav
    n = len(temp_nav["date"])
    for i in range(n):
        date = time.strftime('%Y-%m-%d', time.localtime(temp_nav["date"][i] / 1000.))  # 因为返回的时间是个时间戳，所以需要将其转化为正常的时间
        # date:  2025-11-05 , date type: <class 'str'>
        # print("date: ", date, ", date type:", type(date))
        # 链式赋值报错ChainedAssignmentError, 原因：temp_nav是CoW机制下的一个受保护的副本（直接修副本无效，Pandas 抛出错误警告你这种操作是无效的 ）
        # temp_nav["date"][i] = time.strftime('%Y-%m-%d', time.localtime(temp_nav["date"][i] / 1000.))
        '''
        直接赋值 temp_nav.loc[i, "date"] = date 报如下错误
        LossySetitemError
        raise TypeError(f"Invalid value '{other}' for dtype '{self.values.dtype}'")
        TypeError: Invalid value '2015-05-06' for dtype 'int64'
        这个错误是 Pandas 2.1 及更高版本中一项严格的新规导致的。它明确禁止了静默的数据类型转换。
        这个报错说明你正在尝试将一个字符串（如日期 '2015-05-06'）赋值给一个原本是整数类型（int64）的列。
        现在需要显示数据类型转换，将int64转成object(string)
        temp_nav['date'] = temp_nav['date'].astype(object)
        '''
        temp_nav['date'] = temp_nav['date'].astype(object)
        # 推荐写法：使用 .loc[row, column] 索引器
        temp_nav.loc[i, "date"] = date
    temp_nav = temp_nav.set_index('date')  # 将时间设置为索引
    temp_cumnav = re.findall(r"Data_ACWorthTrend\s\=\s(\[.+\]);\/\*累计收益率走势\*\/", fund_info)[0]  # 运用正则表达式，提取累计净值
    temp_cumnav = eval(temp_cumnav)  # 累计净值的文本不是字典格式，是list格式，因此使用eval函数，将文本转化为list
    temp_cumnav = pd.DataFrame(temp_cumnav)  # 将list转化为dataframe
    temp_cumnav.rename(columns={0: "date", 1: "cumnav"}, inplace=True)  # 从新修改列名
    m = len(temp_cumnav["date"])
    for i in range(m):
        temp_cumnav['date'] = temp_cumnav['date'].astype(object)
        temp_cumnav.loc[i, "date"] = time.strftime('%Y-%m-%d', time.localtime(temp_cumnav["date"][i] / 1000.))  # 因为返回的时间是个时间戳，所以需要将其转化为正常的时间
    temp_cumnav = temp_cumnav.set_index('date')  # 将时间设置为索引
    fund_nav = pd.concat([temp_nav, temp_cumnav], axis=1, join="inner")  # 将两个dataframe表格按照index进行合并
    return fund_nav


fund_info = history_fund_info("002692")
print(type(fund_info))
# print(fund_info.head())
print(fund_info)

# def main():
#     history_fund_info('002692')
#
#
# if __name__ == "__main__":
#     main()
