
import pandas as pd
import matplotlib.pyplot as plt

# 测试绘制基金净值拆线图
def fund_nav_line():
    # temp_nav 是从某个数据源（如API或文件）获取的列表数据
    temp_nav = [
        {'date': '2026-04-01', 'nav': 1.0},
        {'date': '2026-04-02', 'nav': 1.1},
        {'date': '2026-04-03', 'nav': 1.3},
        {'date': '2026-04-04', 'nav': 1.4},
        {'date': '2026-04-05', 'nav': 1.2},
        {'date': '2026-04-06', 'nav': 1.1},
        {'date': '2026-04-07', 'nav': 1.5},
        {'date': '2026-04-08', 'nav': 1.4},
        {'date': '2026-04-09', 'nav': 1.3},
        {'date': '2026-04-10', 'nav': 1.2},
    ]

    # 正确的用法是使用 pandas 的 DataFrame
    fund_df = pd.DataFrame(temp_nav)  # 将数据列表转换为 DataFrame 表格

    # 找到历史最高净值及其日期
    max_row = fund_df.loc[fund_df['nav'].idxmax()]
    max_nav = max_row['nav']
    max_date = max_row['date']

    # --- 关键配置：解决 Mac 下中文乱码和负号方块问题 ---
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']  # Mac 自带字体，支持中文
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号 '-' 显示为方块的问题
    # ---------------------------------------------------

    # 创建一个新的画布（图形窗口），并将其尺寸设置为宽12英寸、高6英寸
    plt.figure(figsize=(12, 6))
    # 绘制净值主曲线(蓝色实线)，标出历史最高点, alpha=0.8增加一点透明度，看起来更柔和
    plt.plot(fund_df['date'], fund_df['nav'], label='单位净值', color='#2E86AB', linewidth=1.5, alpha=0.8)
    # 绘制历史最高点水平参考线(红色虚线), alpha=0.5, 虚线淡一点，不要抢了数据的风头
    plt.axhline(y=max_nav, color='red', linestyle='--', alpha=0.5, label='水平参考线')
    # 标记最高点, edgecolors='white'给绿点加个白边，更立体
    plt.scatter(max_date, max_nav, color='green', s=100, zorder=5, label='历史最高点', edgecolors='white')
    # 标题与标签
    plt.title('基金历史净值走势与最高点', fontsize=16, fontweight='bold')
    plt.xlabel('净值日期', fontsize=12)
    plt.ylabel('单位净值', fontsize=12)

    # 图例与网格, shadow=True图例加个阴影
    plt.legend(loc='upper left', frameon=True, shadow=True)
    plt.grid(True, linestyle='--', alpha=0.7)

    # --- 优化日期显示 (防止重叠) ---
    # 旋转 X 轴日期标签，防止重叠
    # plt.xticks(rotation=45)
    # 自动旋转 X 轴 的净值日期标签，防止重叠, autofmt_xdate() 比 xticks(rotation=45) 更智能，它会自动调整日期的对齐方式（左对齐/右对齐），防止文字互相遮挡。
    plt.gcf().autofmt_xdate()
    # 如果你想更精细控制，比如每一年显示一个刻度，可以用下面这行代替上面那行：
    # plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    # plt.gca().xaxis.set_major_locator(mdates.YearLocator())

    # 自动调整布局，防止标签被遮挡
    plt.tight_layout()
    # 显示图表
    plt.show()

fund_nav_line()