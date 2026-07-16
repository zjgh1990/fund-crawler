import requests
import re
import mysql.connector
from bs4 import BeautifulSoup

class FundSpiderAPI:
    def __init__(self, db_config):
        self.db_config = db_config
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://fundf10.eastmoney.com/'
        }

    def fetch_data(self, fund_code, page=1):
        """直接调用天天基金的历史净值数据接口"""
        # 这个接口返回的是一段 JS 代码，包含 HTML 表格
        url = f"https://fundf10.eastmoney.com/F10DataApi.aspx?type=lsjz&code={fund_code}&page={page}&per=20"
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                # 提取 JS 字符串中的 HTML 内容
                html_match = re.search(r'content:"(.*?)"', response.text)
                if html_match:
                    html_content = html_match.group(1)
                    # 处理转义字符
                    html_content = html_content.replace('\\"', '"').replace('\\/', '/')
                    return html_content
            return None
        except Exception as e:
            print(f"Fetch error: {e}")
            return None

    def parse_data(self, html_content, fund_code):
        if not html_content:
            return []
        
        soup = BeautifulSoup(html_content, 'html.parser')
        rows = soup.find_all('tr')[1:] # 跳过表头
        data = []
        for row in rows:
            cols = row.find_all('td')
            if len(cols) < 7: continue
            
            # 清洗数字
            def to_float(s):
                try:
                    return float(s.strip().replace('%', '')) if s.strip() and s.strip() != '---' else None
                except:
                    return None

            data.append((
                fund_code,
                cols[0].text.strip(), # 日期
                to_float(cols[1].text), # 单位净值
                to_float(cols[2].text), # 累计净值
                cols[3].text.strip(), # 日增长率
                cols[4].text.strip(), # 申购状态
                cols[5].text.strip(), # 赎回状态
                cols[6].text.strip()  # 分红
            ))
        return data

    def save_to_db(self, data):
        if not data: return
        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        query = """
        INSERT INTO fund_history 
        (fund_code, net_value_date, unit_net_value, accumulated_net_value, daily_growth_rate, subscription_status, redemption_status, dividend_payout)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
        unit_net_value=VALUES(unit_net_value), 
        accumulated_net_value=VALUES(accumulated_net_value)
        """
        cursor.executemany(query, data)
        conn.commit()
        print(f"Saved {len(data)} records.")
        cursor.close()
        conn.close()

if __name__ == "__main__":
    config = {
        'host': '127.0.0.1', 'user': 'root', 'password': '', 'database': 'fund_db', 'unix_socket': '/tmp/mysqld.sock'
    }
    spider = FundSpiderAPI(config)
    fund_code = "000001"
    print(f"Crawling {fund_code} via API...")
    html = spider.fetch_data(fund_code, page=1)
    data = spider.parse_data(html, fund_code)
    spider.save_to_db(data)
