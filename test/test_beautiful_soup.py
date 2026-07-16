# 示例Python代码
import requests
from bs4 import BeautifulSoup # pip install bs4
from requests.exceptions import HTTPError, Timeout, ConnectionError

# 保持会话调用
# with requests.Session() as session:
#     session.get('http://example.com/login')
#     response = session.get('http://example.com/protected')


response = {}
try:
    # 发送请求获取基金净值页面
    response = requests.get('http://fund.eastmoney.com/fund.html', timeout=10)
    response.encoding = response.apparent_encoding # 防止乱码
    print('请求响应状态码: ', response.status_code)
    response.raise_for_status()  # 当HTTP状态码不是200时抛异常
except HTTPError as http_err:
    print(f'HTTP error occurred: {http_err}')
except Timeout as timeout_err:
    print(f'Timeout error occurred: {timeout_err}')
except ConnectionError as conn_err:
    print(f'Connection error occurred: {conn_err}')
except Exception as err:
    print(f'An error occurred: {err}')
else:
    print('Request was successful!')

soup = BeautifulSoup(response.text, 'html.parser')

# for fund in soup.find_all('tr', class_='fund-row'):
#     fund_code = fund.find('td', class_='fund-code').text


# 解析基金净值信息（需要根据实际页面结构调整）
# 基金代码 基金名称 基金净值 净值日期
fund_table = soup.find('table', id='oTable')
i = 0

print('基金代码', '基金名称', '基金日期', '净值净值')
for fund_tr in fund_table.find_all('tr'):
    td_result_set = fund_tr.find_all('td')
    if len(td_result_set) <= 4:
        continue
    fund_code = td_result_set[3].text

    """
    <td class="tol">
        <nobr><a title="东方人工智能主题混合C" href="017811.html">东方人工智能主题混合C</a><a
                href="017811.html">估值图</a><a href="//fund.eastmoney.com/ba/list,of017811.html">基金吧</a></nobr>
    </td>
    td_result_set[4].find_next('a').text
    结果：东方人工智能主题混合C
    """
    fund_name = td_result_set[4].find_next('a').text

    """
     <td class="dwjz black">2.0518
        <div>04-27</div>
    </td>
    td_result_set[5].get_text('#') 
    结果：2.0518#04-27
    """
    td_str = td_result_set[5].get_text('#')
    if '#' not in td_str:
        continue
    td_split = td_str.split('#')
    fund_date = '2026-' + td_split[1]
    fund_nav = td_split[0]
    print(fund_code, fund_name, fund_date, fund_nav)
    if i == 10:
        break
    i += 1
