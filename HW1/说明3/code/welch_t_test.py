import akshare as ak
import pandas as pd
from scipy import stats
import warnings

warnings.filterwarnings('ignore')

def run_ttest_only():
    symbol = "sh000300"
    name = "沪深300"
    
    print(f"正在拉取 {name} 数据进行统计检验...\n")
    df = ak.stock_zh_index_daily(symbol=symbol)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)

    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750

    # 1. 计算样本数据
    # 1年期滚动收益率
    sample_1y = (df['close'] / df['close'].shift(TRADING_DAYS_1Y) - 1.0).dropna()
    # 3年期年化滚动收益率
    sample_3y = ((df['close'] / df['close'].shift(TRADING_DAYS_3Y)) ** (1/3) - 1.0).dropna()

    # 2. 进行 Welch's t-检验 (不假设方差相等，equal_var=False)
    t_stat, p_value = stats.ttest_ind(sample_1y, sample_3y, equal_var=False)

    # 3. 打印学术级输出报告
    print("=" * 60)
    print(f"【双样本 Welch's t-检验结果报告 - {name}】")
    print("-" * 60)
    print(f"1年期样本数 (N1): {len(sample_1y)}")
    print(f"3年期样本数 (N2): {len(sample_3y)}")
    print(f"1年期均值: {sample_1y.mean() * 100:.2f}% | 3年期(年化)均值: {sample_3y.mean() * 100:.2f}%")
    print("-" * 60)
    print(f"T 统计量 (t-statistic):  {t_stat:.4f}")
    print(f"P 值 (p-value):        {p_value:.4e}") 
    print("-" * 60)
    
    # 自动给出结论
    if p_value < 0.01:
        print("结论：在 1% 的极显著水平下，拒绝原假设。")
        print("     1年期与3年期年化收益率的均值存在【极显著】的统计学差异。")
    elif p_value < 0.05:
        print("结论：在 5% 的显著水平下，拒绝原假设。")
        print("     1年期与3年期年化收益率的均值存在【显著】的统计学差异。")
    else:
        print("结论：接受原假设。")
        print("     均值差异在统计学上不显著（P > 0.05）。拉长投资期限未能显著改变年化预期收益。")
    print("=" * 60)

if __name__ == "__main__":
    run_ttest_only()