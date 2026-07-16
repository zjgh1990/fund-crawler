import akshare as ak
import pandas as pd


def get_fund_max_nav(fund_code):
    """
    获取指定基金的历史最高净值
    :param fund_code: 基金代码 (字符串，例如 '008205')
    """
    print(f"正在获取基金 {fund_code} 的历史数据...")

    try:
        # 使用 akshare 获取天天基金网的开放式基金历史净值数据
        # 这个接口返回的是 DataFrame，包含净值日期、单位净值、日增长率
        fund_df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势", period="今年来")

        # 数据清洗：
        # 1. 确保 '净值日期' 列是时间格式
        fund_df['净值日期'] = pd.to_datetime(fund_df['净值日期'])
        # 2. 将 '单位净值'转换为数字格式 (处理可能存在的非数字字符)
        fund_df['单位净值'] = pd.to_numeric(fund_df['单位净值'])

        # 按日期排序，确保时间线正确
        fund_df = fund_df.sort_values('净值日期')

        # 查找历史最高单位净值及其对应的日期
        max_nav_row = fund_df.loc[fund_df['单位净值'].idxmax()]


        # 这个接口返回的是 DataFrame，包含净值日期、累计净值
        fund_df2 = ak.fund_open_fund_info_em(symbol=fund_code, indicator="累计净值走势", period="今年来")
        # 数据清洗：
        # 1. 确保 '净值日期' 列是时间格式
        fund_df2['净值日期'] = pd.to_datetime(fund_df2['净值日期'])

        # 2. 将 '累计净值' 转换为数字格式 (处理可能存在的非数字字符)
        fund_df2['累计净值'] = pd.to_numeric(fund_df2['累计净值'])

        # 按日期排序，确保时间线正确
        fund_df2 = fund_df2.sort_values('净值日期')

        # 查找历史最高累计净值（更能反映真实收益，包含分红）
        max_acc_nav_row = fund_df2.loc[fund_df2['累计净值'].idxmax()]

        print("\n" + "=" * 30)
        print(f"📊 基金代码: {fund_code}")
        print(f"📈 历史最高【单位净值】: {max_nav_row['单位净值']}")
        print(f"📅 出现日期: {max_nav_row['净值日期'].strftime('%Y-%m-%d')}")
        print("-" * 30)
        print(f"💰 历史最高【累计净值】: {max_acc_nav_row['累计净值']}")
        print(f"📅 出现日期: {max_acc_nav_row['净值日期'].strftime('%Y-%m-%d')}")
        print("=" * 30)

        return fund_df

    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
        print("💡 提示：请检查基金代码是否正确，或网络连接是否正常。")


# --- 主程序入口 ---
if __name__ == "__main__":
    # 在这里输入你想查询的基金代码
    fund_code = "002692"  # 示例代码：易方达优质精选混合
    get_fund_max_nav(fund_code)
