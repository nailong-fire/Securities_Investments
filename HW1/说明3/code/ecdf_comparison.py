import akshare as ak
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import warnings

warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def plot_ecdf_only():
    symbol = "sh000300"
    name = "沪深300"
    
    print(f"正在拉取 {name} 数据并绘制 ECDF 图...")
    df = ak.stock_zh_index_daily(symbol=symbol)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)

    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750

    # 1. 计算样本数据
    sample_1y = (df['close'] / df['close'].shift(TRADING_DAYS_1Y) - 1.0).dropna()
    sample_3y = ((df['close'] / df['close'].shift(TRADING_DAYS_3Y)) ** (1/3) - 1.0).dropna()

    # 2. 准备绘图
    plt.figure(figsize=(10, 6), dpi=150)
    
    # 定义计算 ECDF 的内置函数
    def get_ecdf(data):
        x = np.sort(data)
        y = np.arange(1, len(x) + 1) / len(x)
        return x, y

    x1, y1 = get_ecdf(sample_1y)
    x3, y3 = get_ecdf(sample_3y)

    # 绘制两条 ECDF 曲线
    plt.plot(x1, y1, label='1年期持有期收益率 ECDF', color='steelblue', linewidth=2)
    plt.plot(x3, y3, label='3年期持有期(年化)收益率 ECDF', color='darkorange', linewidth=2)

    # 3. 计算并标注关键的“亏损概率” (收益率 < 0 的概率)
    prob_loss_1y = np.mean(sample_1y < 0)
    prob_loss_3y = np.mean(sample_3y < 0)

    # 画一条贯穿 y 轴的红线，代表 0 收益的分界线
    plt.axvline(0, color='red', linestyle='--', alpha=0.6, label='盈亏平衡线 (0%)')
    
    # 添加带箭头的注释，直接指明亏损概率
    plt.annotate(f'1年期亏损概率: {prob_loss_1y:.1%}', xy=(0, prob_loss_1y), xytext=(-0.25, prob_loss_1y + 0.1),
                 arrowprops=dict(arrowstyle='->', color='steelblue', lw=1.5), fontsize=11)
    plt.annotate(f'3年期亏损概率: {prob_loss_3y:.1%}', xy=(0, prob_loss_3y), xytext=(0.1, prob_loss_3y - 0.1),
                 arrowprops=dict(arrowstyle='->', color='darkorange', lw=1.5), fontsize=11)

    # 4. 图表美化
    plt.title(f"{name}：1年期 vs 3年期投资收益率累积概率分布 (ECDF)", fontsize=15, fontweight='bold', pad=15)
    plt.xlabel("收益率 (Return)", fontsize=12)
    plt.ylabel("累积概率 (即落在该收益率以下的概率)", fontsize=12)
    plt.grid(True, linestyle=':', alpha=0.5)
    plt.legend(loc='lower right')
    
    # 格式化 X 轴和 Y 轴为百分比
    plt.gca().xaxis.set_major_formatter(PercentFormatter(1))
    plt.gca().yaxis.set_major_formatter(PercentFormatter(1))

    plt.tight_layout()
    plt.savefig("ecdf_comparison.png")
    print("✅ ECDF 图表已生成并保存为 ecdf_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_ecdf_only()