
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


fund_code = '002692'


print(f"[*] 正在通过 Selenium 模式抓取基金 {fund_code}...")

chrome_options = Options()
# 1. 让浏览器进入“无头模式”（Headless Mode），即不显示图形界面，在后台静默运行。
chrome_options.add_argument('--headless=new')

# 设置一个较大的窗口尺寸，方便观察（仅当headless不设置时有效，此时selenium在前台运行）
chrome_options.add_argument('--window-size=1920,1080')

# 2. 解决权限和共享内存问题
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
# 3. 禁用GPU加速（防止部分服务器环境报错）
chrome_options.add_argument('--disable-gpu')

try:
    # 4. 自动管理驱动版本，避免版本不匹配导致的卡死
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    # 设置页面加载超时，防止网页卡死脚本
    driver.set_page_load_timeout(30)
    print("✅ 驱动初始化完成，Selenium 启动成功！")

except Exception as e:
    print(f"❌ Selenium 启动失败: {e}")
    # 确保退出时关闭浏览器，防止僵尸进程
    if 'driver' in locals():
        driver.quit()

try:
    # 模拟浏览器抓取页面数据 start...
    url = f'https://fundf10.eastmoney.com/jjjz_{fund_code}.html'
    # 打开目标网页
    driver.get(url)

    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('div', id='jztable').find_next('table')
    rows = table.find_all('tr')
    first_row = rows[1]
    tds = first_row.find_all('td')
    fund_date = tds[0].text
    fund_nav = tds[1].text
    print('基金代码', '基金日期', '净值净值')
    print(fund_code, fund_date, fund_nav)
    # 模拟浏览器抓取页面数据 end

    # 模拟页面点击按钮 start
    try:
        print('模拟点击"下一页"')
        next_btn = driver.find_element(By.XPATH, '//*[@id="pagebar"]/div[1]/label[8]')
        driver.execute_script("arguments[0].click();", next_btn)

        # 如果目标元素在iframe中，先切换到 iframe
        # driver.switch_to.frame("iframe_name_or_id")

        # 方式一：采用监听的方式等待数据加载
        # 1. 初始化等待对象：最长等 10 秒
        # driver.implicitly_wait(0)  # 禁用隐式等待
        wait = WebDriverWait(driver, 10)
        """
        设置EC等待条件，常见的4种
        1）presence_of_element_located：直到被 监听 的元素在 DOM 里就行, 并不要求元素一定是可见的（比如它可能是隐藏的，或者宽高为0）。
        2）visibility_of_element_located：直到被 监听 的元素存在且可见
        3）element_to_be_clickable： 直到被 监听 的元素可见且可点击（没被禁用）
        4）text_to_be_present_in_element：直到被 监听 的元素内包含特定文本
        注意事项：
        EC全称是Expected Conditions，上面1，2，3属于定位元素型条件，返回selenium的WebElement或'数据加载中'，4属于判断型条件，返回布尔值
        """
        element = wait.until(
            # 直到 ID 为 'jztable' 的元素内包含特定文本“2026-03-27”时停止等待，注意第一个参数是元组类型：(By.ID, "jztable")
            # EC.text_to_be_present_in_element((By.ID, "jztable"), '2026-03-27')
            # 直到 指定XPATH 的元素 存在且可见时停止等待
            EC.visibility_of_element_located((By.XPATH, '//*[@id="jztable"]/table/tbody/tr[1]'))
        )

        # 方式二：写死线程睡眠来实现等待数据加载
        # ********start*******
        # 等待表格动态加载完 或 加载提示消失（有时候上面的WebDriverWait不生效）
        # time.sleep(3)
        # # 滚动到页面底部以触发加载（如果需要）
        # driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        # time.sleep(2)
        # ********end*******

        print('located element: ', element)
        if '数据加载中...' == element:
            raise ValueError("数据加载中...")

        # 抓取动态内容
        # dynamic_content = driver.find_element(By.ID, 'jztable').text

        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        table = soup.find('div', id='jztable').find_next('table')

        rows = table.find_all('tr')
        first_row = rows[1]
        tds = first_row.find_all('td')
        fund_date = tds[0].text
        fund_nav = tds[1].text
        print('基金代码', '基金日期', '净值净值')
        print(fund_code, fund_date, fund_nav)
    except Exception as e:
        print(f"❌ 未找到下一页按钮，停止抓取: {e}")
finally:
    # 确保退出时关闭浏览器，防止僵尸进程
    if 'driver' in locals():
        driver.quit()


