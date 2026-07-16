"""
天天基金数据抓取程序 (Final Version)
功能：抓取基金历史净值数据并存储至 MySQL
技术栈：requests, Selenium, BeautifulSoup, 正则表达式, MySQL
"""

import requests
import re
import time
import mysql.connector
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class FundCrawler:
    def __init__(self, db_config):
        self.db_config = db_config
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://fundf10.eastmoney.com/'
        }

    def _get_db_connection(self):
        """获取数据库连接"""
        return mysql.connector.connect(**self.db_config)

    def parse_table_html(self, html_content, fund_code):
        """使用 BeautifulSoup 和正则提取数据"""
        if not html_content:
            return []
        
        soup = BeautifulSoup(html_content, 'html.parser')
        # 兼容多种可能的表格标识
        table = soup.find('table', id='jztable') or soup.find('table', class_='w780') or soup.find('table')
        
        if table:
            rows = table.find_all('tr')
            # 如果第一行包含“日期”字样，通常是表头，需要跳过
            if rows and '日期' in rows[0].text:
                rows = rows[1:]
        else:
            rows = soup.find_all('tr')

        if not rows:
            return []

        data = []
        for row in rows:
            cols = row.find_all('td')
            if len(cols) < 7: continue
            
            # 数据提取与清洗
            date = cols[0].text.strip()
            
            def clean_num(text):
                # 使用正则提取数字（包括小数点和负号）
                match = re.search(r'[-+]?\d*\.\d+|\d+', text.strip())
                return float(match.group()) if match else None

            unit_nv = clean_num(cols[1].text)
            acc_nv = clean_num(cols[2].text)
            growth_rate = cols[3].text.strip()
            sub_status = cols[4].text.strip()
            red_status = cols[5].text.strip()
            dividend = cols[6].text.strip()

            data.append((
                fund_code, date, unit_nv, acc_nv, 
                growth_rate, sub_status, red_status, dividend
            ))
        return data

    def crawl_via_api(self, fund_code, pages=1):
        """模式1：使用 requests 请求数据接口 (高效稳定)"""
        print(f"[*] 正在通过 API 模式抓取基金 {fund_code}...")
        all_data = []
        for page in range(1, pages + 1):
            url = f"https://fundf10.eastmoney.com/F10DataApi.aspx?type=lsjz&code={fund_code}&page={page}&per=20"
            try:
                resp = requests.get(url, headers=self.headers, timeout=10)
                if resp.status_code == 200:
                    # 提取 JS 中的 HTML 字符串内容
                    match = re.search(r'content:"(.*?)"', resp.text)
                    if match:
                        html = match.group(1).replace('\\"', '"').replace('\\/', '/')
                        page_data = self.parse_table_html(html, fund_code)
                        all_data.extend(page_data)
                        print(f"    第 {page} 页抓取成功，获取 {len(page_data)} 条记录")
                time.sleep(1) # 礼貌抓取
            except Exception as e:
                print(f"    第 {page} 页抓取失败: {e}")
        return all_data

    def crawl_via_selenium(self, fund_code, pages=1):
        """模式2：使用 Selenium 模拟浏览器 (绕过复杂反爬)"""
        print(f"[*] 正在通过 Selenium 模式抓取基金 {fund_code}...")
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        all_data = []
        
        try:
            url = f"https://fundf10.eastmoney.com/jjjz_{fund_code}.html"
            driver.get(url)
            
            for i in range(1, pages + 1):
                # 等待数据加载
                time.sleep(3)
                html = driver.page_source
                page_data = self.parse_table_html(html, fund_code)
                all_data.extend(page_data)
                print(f"    第 {i} 页抓取成功，获取 {len(page_data)} 条记录")
                
                if i < pages:
                    # 寻找并点击“下一页”
                    try:
                        next_btn = driver.find_element(By.XPATH, "//a[text()='下一页']")
                        driver.execute_script("arguments[0].click();", next_btn)
                    except:
                        print("    未找到下一页按钮，停止抓取")
                        break
        finally:
            driver.quit()
        return all_data

    def save_to_mysql(self, data):
        """将数据存入 MySQL"""
        if not data:
            print("[!] 无数据可存储")
            return
        
        conn = self._get_db_connection()
        cursor = conn.cursor()
        
        sql = """
        INSERT INTO fund_history 
        (fund_code, net_value_date, unit_net_value, accumulated_net_value, daily_growth_rate, subscription_status, redemption_status, dividend_payout)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
        unit_net_value=VALUES(unit_net_value), 
        accumulated_net_value=VALUES(accumulated_net_value),
        daily_growth_rate=VALUES(daily_growth_rate)
        """
        try:
            cursor.executemany(sql, data)
            conn.commit()
            print(f"[+] 成功存入 {len(data)} 条记录到数据库")
        except mysql.connector.Error as e:
            print(f"[!] 数据库存储失败: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    # 数据库配置
    MYSQL_CONFIG = {
        'host': '127.0.0.1',
        'user': 'root',
        'password': '',
        'database': 'fund_db',
        'unix_socket': '/tmp/mysqld.sock' # 针对当前环境的特殊配置
    }

    crawler = FundCrawler(MYSQL_CONFIG)
    
    # 示例：抓取华夏成长混合 (000001) 的前 3 页数据
    target_fund = "000001"
    
    # 优先使用 API 模式，如果失败可切换到 selenium 模式
    results = crawler.crawl_via_api(target_fund, pages=3)

    if not results:
        results = crawler.crawl_via_selenium(target_fund, pages=3)
    
    # 存储结果
    crawler.save_to_mysql(results)
