import requests
from bs4 import BeautifulSoup
import re
import time
import mysql.connector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 使用selenium抓数据
class FundSpider:
    def __init__(self, db_config):
        self.db_config = db_config
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://fundf10.eastmoney.com/'
        }
        self.conn = None
        self.cursor = None

    def connect_db(self):
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("Connected to MySQL database")
        except mysql.connector.Error as err:
            print(f"Error: {err}")

    def close_db(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("Database connection closed")

    def save_to_db(self, data):
        if not data:
            print("No data to save")
            return
        query = """
        INSERT INTO fund_history 
        (fund_code, net_value_date, unit_net_value, accumulated_net_value, daily_growth_rate, subscription_status, redemption_status, dividend_payout)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
        unit_net_value=VALUES(unit_net_value), 
        accumulated_net_value=VALUES(accumulated_net_value),
        daily_growth_rate=VALUES(daily_growth_rate)
        """
        try:
            self.cursor.executemany(query, data)
            self.conn.commit()
            print(f"Successfully saved {len(data)} records to database")
        except mysql.connector.Error as err:
            print(f"Error saving to DB: {err}")
            self.conn.rollback()

    def parse_html(self, html_content, fund_code):
        """使用 BeautifulSoup 解析历史净值表格"""
        soup = BeautifulSoup(html_content, 'html.parser')
        # 天天基金的历史净值表格通常在 id="jztable" 或 class="w780" 的 table 中
        table = soup.find('table', id='jztable') or soup.find('table', class_='w780')
        if not table:
            print("Table not found in HTML")
            return []

        rows = table.find_all('tr')[1:] # 跳过表头
        parsed_data = []
        for row in rows:
            cols = row.find_all('td')
            if len(cols) < 7:
                continue
            
            date = cols[0].text.strip()
            unit_nv = cols[1].text.strip()
            acc_nv = cols[2].text.strip()
            growth_rate = cols[3].text.strip()
            sub_status = cols[4].text.strip()
            red_status = cols[5].text.strip()
            dividend = cols[6].text.strip()

            # 数据清洗
            def clean_float(val):
                if not val or val == '---':
                    return None
                # 使用正则提取数字部分
                match = re.search(r'[-+]?\d*\.\d+|\d+', val)
                return float(match.group()) if match else None

            parsed_data.append((
                fund_code,
                date,
                clean_float(unit_nv),
                clean_float(acc_nv),
                growth_rate,
                sub_status,
                red_status,
                dividend
            ))
        return parsed_data

    def fetch_with_selenium(self, fund_code, pages=1):
        """使用 Selenium 模拟浏览器抓取"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        all_data = []
        
        try:
            # 访问历史净值页面
            url = f"https://fundf10.eastmoney.com/jjjz_{fund_code}.html"
            driver.get(url)
            print(f"Navigated to {url}")
            
            for i in range(1, pages + 1):
                print(f"Processing page {i}...")
                # 等待表格或加载提示消失
                time.sleep(3) 
                
                # 滚动到页面底部以触发加载（如果需要）
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                html = driver.page_source
                page_data = self.parse_html(html, fund_code)
                print(f"Found {len(page_data)} records on page {i}")
                all_data.extend(page_data)
                
                if i < pages:
                    try:
                        # 查找“下一页”按钮并点击
                        # 尝试多种选择器
                        next_btn = None
                        buttons = driver.find_elements(By.TAG_NAME, "a")
                        for btn in buttons:
                            if btn.text == "下一页":
                                next_btn = btn
                                break
                        
                        if next_btn:
                            driver.execute_script("arguments[0].click();", next_btn)
                            print("Clicked 'Next' button")
                        else:
                            print("Next button not found")
                            break
                    except Exception as e:
                        print(f"Pagination error: {e}")
                        break
        finally:
            driver.quit()
        
        return all_data

if __name__ == "__main__":
    DB_CONFIG = {
        'host': '127.0.0.1',
        'user': 'root',
        'password': '',
        'database': 'fund_db',
        'unix_socket': '/tmp/mysqld.sock'
    }

    fund_code = "000001" 
    spider = FundSpider(DB_CONFIG)
    spider.connect_db()
    
    print(f"Starting crawl for {fund_code}...")
    data = spider.fetch_with_selenium(fund_code, pages=1) # 先抓1页测试
    
    if data:
        spider.save_to_db(data)
    
    spider.close_db()
