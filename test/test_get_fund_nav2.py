import json
import requests

# 获取基金实时信息(当前基金净值获取)
# “基金净值”最标准的英文表达是 Net Asset Value，在金融圈通常直接简称为 NAV。
# NAV per Share：单位净值（我们日常最常看的指标）
# Accumulated NAV：累计净值（单位净值 + 历史累计分红）
def get_fund_nav(fund_code):
    """
    从天天基金获取基金最新净值, 注意：此接口是返回当天的数据，如果非工作日，返回前一天的数据。
    :param fund_code: 基金代码，如 '000001'
    :return: 当前净值、净值日期
    """
    # url = "http://fundgz.1234567.com.cn/js/%s.js" % code
    # url = f"http://fund.eastmoney.com/pingzhongdata/{fund_code}.js"
    url = f"https://www.morningstar.cn/fund/{fund_code}.html"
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
            '''
            {
                "fundcode": "002692",
                "name": "富国创新科技混合A",
                "jzrq": "2026-04-22”, // 净值日期
                "dwjz": "4.4760”, // 单位净值
                "gsz": "4.4473”, // 估计净值
                "gszzl": "-0.64”, // 估计涨跌幅
                "gztime": "2026-04-23 15:00” // 估计时间
            }
            '''
            nav = float(data.get('dwjz', 0))  # 单位净值
            nav_date = data.get('jzrq', '')  # 净值日期（上一个交易日）
            return nav, nav_date
        else:
            raise ValueError("未找到净值数据")
    except Exception as e:
        print(f"获取净值失败：{e}")
        return None, None

fund_info = get_fund_nav('002692')
print(type(fund_info))
print("nav_date:", fund_info[1], ", nav:", fund_info[0])

# def main():
#     history_fund_info('002692')
#
#
# if __name__ == "__main__":
#     main()
