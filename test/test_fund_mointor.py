import akshare as ak
import pandas as pd
from datetime import datetime

from test_re_find_all import fund_info


# 面向对象写法
class FundMonitor:
    def __init__(self, fund_code, buy_price, buy_date_str, profit_threshold=0.15, drawdown_threshold=0.08):
        """
        初始化监控器
        :param fund_code: 基金代码 (如 '002692')
        :param buy_price: 你的买入成本价
        :param buy_date_str: 买入日期 'YYYY-MM-DD'
        :param profit_threshold: 目标收益率 (默认 15%)
        :param drawdown_threshold: 最大回撤容忍度 (默认 8%)
        """
        self.fund_code = fund_code
        self.buy_price = buy_price
        self.buy_date = pd.to_datetime(buy_date_str)
        self.profit_threshold = profit_threshold
        self.drawdown_threshold = drawdown_threshold

    def get_latest_data(self):
        """获取基金历史净值数据"""
        print(f"📡 正在获取 {self.fund_code} 的最新数据...")
        try:
            # 使用 akshare 获取场外基金历史净值
            fund_df = ak.fund_open_fund_info_em(symbol=self.fund_code, indicator="单位净值走势")

            # 数据清洗
            fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
            fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'])

            # 按日期排序并筛选买入日期之后的数据
            fund_df = fund_df.sort_values('净值日期')
            fund_df = fund_df[fund_df['净值日期'] >= self.buy_date]

            return fund_df
        except Exception as e:
            print(f"❌ 数据获取失败: {e}")
            return None

    def check_status(self):
        """核心判断逻辑"""
        fund_df = self.get_latest_data()
        if fund_df is None or fund_df.empty:
            return

        # 1. 获取当前最新数据点
        current_nav = fund_df['单位净值'].iloc[-1]
        current_date = fund_df['净值日期'].iloc[-1].strftime('%Y-%m-%d')

        # 2. 计算当前收益率
        current_return = (current_nav - self.buy_price) / self.buy_price

        # 3. 计算持仓期间的最大回撤
        # 找出从买入到现在，这段时间内的历史最高净值
        # 注意：这里要求 fund_df 已经按时间排序，且只包含买入日期之后的数据
        # 如果 fund_df 包含所有历史数据，需要先筛选：history_navs = fund_df[fund_df['净值日期'] >= buy_date]['单位净值']
        max_nav_in_period = fund_df['单位净值'].max()

        """
        动态计算“历史最高”：
        它不是看基金成立以来的历史最高，而是看你买入之后的最高价。
        比如你买入后，基金从 1.5 涨到了 2.0，然后跌回 1.8。脚本会自动识别 2.0 是最高点，计算回撤是 (2.0 - 1.8) / 2.0 = 10%。
        """
        # 计算当前距离最高点的回撤 (计算从最高点回撤了多少)
        # 公式：(最高点 - 当前点) / 最高点
        current_drawdown = (max_nav_in_period - current_nav) / max_nav_in_period

        # --- 策略判断 ---
        signal = "⏳ 观望/持有"
        status_color = "🔵"

        # 情况 A: 还没赚到目标收益 -> 继续熬（不操作）
        if current_return < self.profit_threshold:
            signal = f"未达目标收益 (差 {self.profit_threshold - current_return:.2%})"
            status_color = "🟡"

        # 情况 B: 赚到了目标收益，且回撤未超标 -> 开启移动止盈模式，继续持有 (让利润奔跑)
        elif current_return >= self.profit_threshold and current_drawdown < self.drawdown_threshold:
            signal = f"收益达标({current_return:.2%})，回撤安全({current_drawdown:.2%})，让利润奔跑！"
            status_color = "🟢"

        # 情况 C: 赚到了目标收益，但回撤超标了 -> 触发止盈！(落袋为安)
        elif current_return >= self.profit_threshold and current_drawdown >= self.drawdown_threshold:
            signal = f"⚠️ 触发移动止盈！(收益 {current_return:.2%}, 回撤 {current_drawdown:.2%})"
            status_color = "🔴"

        # --- 打印报告 ---
        print("\n" + "=" * 40)
        print(f"📊 基金监控日报: {self.fund_code}")
        print(f"📅 日期: {current_date}")
        print(f"💰 买入成本: {self.buy_price:.4f}")
        print(f"📈 当前净值: {current_nav:.4f}")
        print(f"🏆 历史最高: {max_nav_in_period:.4f}")
        print("-" * 40)
        print(f"📉 当前收益率: {current_return:.2%}")
        print(f"📉 当前回撤: {current_drawdown:.2%} (阈值: {self.drawdown_threshold:.2%})")
        print("-" * 40)
        print(f"{status_color} 操作建议: {signal}")
        print("=" * 40 + "\n")


# ================= 配置区域 =================
# 假设你买了富国创新科技 (002692)
# 假设买入价 1.5000，买入日期 2025-01-01
# 策略：赚够 20% 后启动监控，从最高点回撤 10% 就卖出
monitor = FundMonitor(
    fund_code="002692",
    buy_price=1.5000,
    buy_date_str="2025-01-01",
    profit_threshold=0.20,  # 20% 止盈目标
    drawdown_threshold=0.10  # 10% 回撤容忍
)

# 运行检查
monitor.check_status()

