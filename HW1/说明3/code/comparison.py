import pandas as pd
import numpy as np
from scipy import stats
import warnings

# 忽略一些pandas的运行时警告
warnings.filterwarnings('ignore')

def calculate_rolling_mdd(price_series, window):
    """计算滚动窗口内的最大回撤"""
    # 计算窗口内的滚动最高价
    rolling_max = price_series.rolling(window=window, min_periods=1).max()
    # 计算每日回撤
    drawdown = price_series / rolling_max - 1.0
    # 计算窗口内的最大回撤（最深跌幅）
    rolling_mdd = drawdown.rolling(window=window, min_periods=1).min()
    return rolling_mdd

def main():
    print("正在加载数据并计算统计指标，请稍候...\n")
    
    # 1. 加载数据
    try:
        # 假设你的文件名为 sh000001_2000_2025.csv，且包含 date 和 close 两列
        df = pd.read_csv('sh000001_2000_2025.csv')
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
    except FileNotFoundError:
        print("未找到 sh000001_2000_2025.csv 文件！请确保文件在当前目录下。")
        return

    # A股一年大约250个交易日
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    RISK_FREE_RATE = 0.02 # 假设无风险利率为 2%

    # 2. 构建核心样本数据
    # 计算 1年期 滚动收益率 (绝对收益)
    df['ret_1y'] = df['close'] / df['close'].shift(TRADING_DAYS_1Y) - 1.0
    
    # 计算 3年期 滚动收益率 (年化收益)
    # 年化公式：(期末/期初) ^ (1/年数) - 1
    df['ret_3y_annualized'] = (df['close'] / df['close'].shift(TRADING_DAYS_3Y)) ** (1/3) - 1.0

    # 计算 1年期 和 3年期 窗口内的最大回撤
    df['mdd_1y'] = calculate_rolling_mdd(df['close'], TRADING_DAYS_1Y)
    df['mdd_3y'] = calculate_rolling_mdd(df['close'], TRADING_DAYS_3Y)

    # 提取非空数据作为统计样本
    sample_1y = df['ret_1y'].dropna()
    sample_3y = df['ret_3y_annualized'].dropna()
    mdd_sample_1y = df['mdd_1y'].dropna()
    mdd_sample_3y = df['mdd_3y'].dropna()

    # 3. 计算统计指标
    metrics = {
        '统计与风险指标': [
            '平均收益率 (Mean)',
            '中位数收益率 (Median)',
            '正收益概率 (Win Rate)',
            '年化波动率 (Volatility)',
            '平均最大回撤 (Avg MDD)',
            '偏度 (Skewness)',
            '峰度 (Kurtosis)',
            '95% 风险价值 (VaR 5%)',
            '夏普比率 (Sharpe Ratio)'
        ],
        '1年期滚动投资': [
            sample_1y.mean(),
            sample_1y.median(),
            (sample_1y > 0).mean(),
            sample_1y.std(),  # 1年期收益率的波动率
            mdd_sample_1y.mean(), # 1年期内平均经历的最大回撤
            stats.skew(sample_1y),
            stats.kurtosis(sample_1y),
            np.percentile(sample_1y, 5), # 底部5%的极差情况
            (sample_1y.mean() - RISK_FREE_RATE) / sample_1y.std()
        ],
        '3年期滚动投资 (年化)': [
            sample_3y.mean(),
            sample_3y.median(),
            (sample_3y > 0).mean(),
            sample_3y.std(),  # 3年期年化收益率的波动率
            mdd_sample_3y.mean(), # 3年期内平均经历的最大回撤
            stats.skew(sample_3y),
            stats.kurtosis(sample_3y),
            np.percentile(sample_3y, 5),
            (sample_3y.mean() - RISK_FREE_RATE) / sample_3y.std()
        ]
    }

    # 4. 格式化输出表单
    results_df = pd.DataFrame(metrics)

    # 定义格式化函数（百分比或保留小数）
    def format_pct(x):
        if isinstance(x, float) and abs(x) < 2: # 粗略判断为比率数据
            return f"{x * 100:.2f}%"
        return f"{x:.2f}"
    
    # 针对偏度、峰度和夏普比率不加百分号，其他加百分号
    for col in ['1年期滚动投资', '3年期滚动投资 (年化)']:
        results_df[col] = [
            f"{metrics[col][0] * 100:.2f}%",  # Mean
            f"{metrics[col][1] * 100:.2f}%",  # Median
            f"{metrics[col][2] * 100:.2f}%",  # Win Rate
            f"{metrics[col][3] * 100:.2f}%",  # Volatility
            f"{metrics[col][4] * 100:.2f}%",  # MDD
            f"{metrics[col][5]:.2f}",         # Skewness
            f"{metrics[col][6]:.2f}",         # Kurtosis
            f"{metrics[col][7] * 100:.2f}%",  # VaR
            f"{metrics[col][8]:.2f}"          # Sharpe
        ]

    # 打印最终结果
    print("-" * 75)
    print(" " * 15 + "A股市场投资期限与收益风险特征对比表 (2000-2025)")
    print("-" * 75)
    # 使用 to_markdown 打印漂亮的表格（如果 pandas 版本较老可能需要安装 tabulate）
    try:
        print(results_df.to_markdown(index=False, stralign="center"))
    except Exception:
        print(results_df.to_string(index=False))
    print("-" * 75)
    print("注: 3年期指标已作年化处理; 假设无风险利率为 2%; VaR 5% 表示最差 5% 情况下的最低收益率。")

if __name__ == "__main__":
    main()