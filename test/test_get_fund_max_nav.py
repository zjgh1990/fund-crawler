
# 获取基金历史最高净值

import akshare as ak
import pandas as pd
# import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")


def get_fund_max_nav(fund_code, start_date="20100101"):

    """
    获取指定基金代码的历史净值数据，返回历史最高净值及日期
    """
    # 获取基金历史净值数据
    fund_df = ak.fund_open_fund_info_em(symbol=fund_code,indicator="单位净值走势",period="成立以来")

    # 数据清洗
    # 确保数据格式正确
    fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
    fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'], errors='coerce')

    # 删除无效数据
    fund_df = fund_df.dropna(subset=['单位净值'])

    if fund_df.empty:
        raise ValueError(f"基金代码 {fund_code} 无有效净值数据")

    # 找到历史最高净值及其日期
    max_row = fund_df.loc[fund_df['单位净值'].idxmax()]
    max_nav = max_row['单位净值']
    max_date = max_row['净值日期'].strftime('%Y-%m-%d')

    print(f"✅ 基金代码：{fund_code}")
    print(f"📊 历史最高净值：{max_nav:.4f}")
    print(f"📅 出现日期：{max_date}")
    print(f"📉 当前净值：{fund_df['单位净值'].iloc[-1]:.4f}")
    print(f"🔄 回撤幅度：{((max_nav - fund_df['单位净值'].iloc[-1]) / max_nav * 100):.2f}%")

    # 绘制净值曲线，标出历史最高点
    # plt.figure(figsize=(12, 6))
    # plt.plot(fund_df['净值日期'], fund_df['单位净值'], label='单位净值', color='#2E86AB', linewidth=1.5)
    # plt.axhline(y=max_nav, color='red', linestyle='--', label=f'历史最高: {max_nav:.4f}')
    # plt.scatter(max_date, max_nav, color='red', s=100, zorder=5, label='历史最高点')
    # plt.title(f'基金 {fund_code} 历史净值走势与最高点', fontsize=16, fontweight='bold')
    # plt.xlabel('日期', fontsize=12)
    # plt.ylabel('单位净值', fontsize=12)
    # plt.legend()
    # plt.grid(True, linestyle='--', alpha=0.7)
    # plt.xticks(rotation=45)
    # plt.tight_layout()
    # plt.show()

    return max_nav, max_date

def check_ak_version():

    # 1. 查看当前安装版本
    print(f"当前版本: {ak.__version__}")

    # 2. 获取最新版本号（通过网络请求官方文档）
    try:
        latest_version = ak.get_latest_version()
        print(f"最新版本: {latest_version}")

        if ak.__version__ == latest_version:
            print("✅ 已经是最新版本")
        else:
            print("⚠️ 发现新版本，建议更新")
    except Exception as e:
        print(f"检查更新失败: {e}")


# 示例：获取华夏上证50ETF（510050）的历史最高净值
if __name__ == "__main__":
    check_ak_version()

    fund_code = "002692"  # 可替换为其他基金代码，如 000051、161129 等
    max_nav, max_date = get_fund_max_nav(fund_code)

'''
✅ 基金代码：002692
📊 历史最高净值：4.4760
📅 出现日期：2026-04-22
📉 当前净值：4.4210
🔄 回撤幅度：1.23%
'''