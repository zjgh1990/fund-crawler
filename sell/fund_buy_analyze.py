import pandas as pd
import numpy as np


class FundAnalyzer:
    """
    基金分析器：通过多维度指标判断基金是否适合买入。
    """

    def __init__(self, fund_code, fund_name):
        self.fund_code = fund_code
        self.fund_name = fund_name
        # 在实际应用中，以下数据应从金融数据API获取
        self.data = self._get_mock_data()

    def _get_mock_data(self):
        """
        获取模拟数据。在实际项目中，请替换为真实数据源。
        基金数据要确认时间窗口，通常有4个窗口
        近3年、近5年、近10年和成立以来
        """
        return {
            '基金规模': 15.5,  # 基金规模（亿元）
            '成立年限': 4.5,  # 成立年限
            '基金经理年限': 5.0,  # 基金经理任职年限
            '管理费率': 0.005,  # 年管理费率 (0.5%)
            '近3年年化收益': 0.12,  # 近3年年化收益率 (12%)
            '最大回撤': -0.25,  # 近3年历史最大回撤 (-25%)
            '夏普比率': 1.6,  # 近3年夏普比率
            'PE百分位': 25.0,  # 跟踪指数的PE历史百分位
            '跟踪误差': 0.002  # 跟踪误差
        }

    def quick_filter(self):
        """
        第一步：快速初筛，排除有明显问题的基金。
        """
        print(f"--- 正在对 [{self.fund_name}] 进行快速初筛 ---")
        reasons = []

        if self.data['成立年限'] < 3:
            reasons.append(f"成立时间过短 ({self.data['成立年限']}年 < 3年)")
        if self.data['基金规模'] < 2:
            reasons.append(f"规模过小 ({self.data['基金规模']}亿 < 2亿)，有清盘风险")
        if self.data['基金经理年限'] < 3:
            reasons.append(f"基金经理经验不足 ({self.data['基金经理年限']}年 < 3年)")

        if reasons:
            print(f"❌ 初筛未通过，原因：{'；'.join(reasons)}")
            return False
        else:
            print("✅ 初筛通过，进入核心分析。")
            return True

    def core_analysis(self):
        """
        第二步：核心深度分析，评估基金的体质。
        """
        print(f"\n--- 正在对 [{self.fund_name}] 进行核心分析 ---")
        analysis_result = {}

        # 1. 长期业绩
        if self.data['近3年年化收益'] > 0.08:  # 假设8%为及格线
            analysis_result['长期业绩'] = "优秀"
        else:
            analysis_result['长期业绩'] = "一般"

        # 2. 风险控制 (最大回撤)
        if self.data['最大回撤'] > -0.20:  # 假设-20%为可接受范围
            analysis_result['风险控制'] = "优秀"
        else:
            analysis_result['风险控制'] = "较差"

        # 3. 性价比 (夏普比率)
        if self.data['夏普比率'] > 1.5:
            analysis_result['性价比'] = "高 (夏普比率 > 1.5)"
        elif self.data['夏普比率'] > 1.0:
            analysis_result['性价比'] = "良好 (夏普比率 > 1.0)"
        else:
            analysis_result['性价比'] = "较低 (夏普比率 < 1.0)"

        # 4. 跟踪误差 (针对指数基金)
        if self.data['跟踪误差'] < 0.005:
            analysis_result['跟踪精度'] = "高"
        else:
            analysis_result['跟踪精度'] = "低"

        for key, value in analysis_result.items():
            print(f" - {key}: {value}")
        return analysis_result

    def valuation_check(self):
        """
        第三步：估值检查，判断当前是否是好的买入时机。
        """
        print(f"\n--- 正在对 [{self.fund_name}] 进行估值检查 ---")
        pe_percentile = self.data['PE百分位']

        if pe_percentile < 30:
            print(f"✅ 估值低估 (PE百分位 {pe_percentile}% < 30%)，是较好的布局时机。")
            return "低估"
        elif 30 <= pe_percentile <= 70:
            print(f"⚠️  估值合理 (PE百分位 {pe_percentile}% 在30%-70%之间)，可正常持有或定投。")
            return "合理"
        else:
            print(f"❌ 估值高估 (PE百分位 {pe_percentile}% > 70%)，建议观望或分批止盈。")
            return "高估"

    def final_decision(self):
        """
        综合所有分析，给出最终决策参考。
        """
        print(f"\n{'=' * 40}")
        print(f"最终决策参考: [{self.fund_name}]")

        # 执行三步分析
        if not self.quick_filter():
            print("结论：不建议买入。")
            return

        analysis = self.core_analysis()
        valuation = self.valuation_check()

        # 综合判断逻辑
        if (analysis['性价比'] in ["高 (夏普比率 > 1.5)", "良好 (夏普比率 > 1.0)"] and
                valuation == "低估"):
            print("结论：综合评分高，建议重点关注，可考虑买入。")
        elif valuation == "合理":
            print("结论：基金质地良好，但当前估值不便宜，可考虑定投。")
        else:
            print("结论：当前时机不佳或基金本身有短板，建议观望。")
        print(f"{'=' * 40}\n")


# --- 使用示例 ---
if __name__ == "__main__":
    # 分析一只名为“示例沪深300ETF”的基金
    my_fund = FundAnalyzer(fund_code="510300", fund_name="示例沪深300ETF")
    my_fund.final_decision()