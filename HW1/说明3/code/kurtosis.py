import akshare as ak
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings

warnings.filterwarnings('ignore')

# 设置中文字体，防止图表中的中文显示为方块 (Windows用SimHei，Mac用Arial Unicode MS)
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def get_index_data(symbol, start_date="2000-01-01"):
    print(f"正在拉取 {symbol} 数据...")
    try:
        df = ak.stock_zh_index_daily(symbol=symbol)
        df['date'] = pd.to_datetime(df['date'])
        df = df[df['date'] >= start_date].sort_values('date').reset_index(drop=True)
        return df[['date', 'close']]
    except Exception as e:
        print(f"获取 {symbol} 失败: {e}")
        return None

def plot_forward_kurtosis():
    indices = {
        "sh000016": "上证50 (大盘价值)",
        "sh000300": "沪深300 (大盘核心)",
        "sh000852": "中证1000 (小盘成长)"
    }
    
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    
    # 创建一个 3 行 1 列的画布，风格与之前保持一致
    fig, axes = plt.subplots(3, 1, figsize=(14, 18), dpi=150)
    fig.suptitle("A股核心宽基指数：入场时点与未来持有期收益率峰度的动态关系", fontsize=18, y=0.96)
    
    for ax, (symbol, name) in zip(axes, indices.items()):
        df = get_index_data(symbol)
        if df is None or df.empty:
            continue
            
        # 1. 计算每日的简单收益率
        df['daily_ret'] = df['close'].pct_change()
        
        # 2. 向前计算滚动峰度 (Kurtosis)
        # 核心技巧：将数据倒序，使用内置的 rolling.kurt() 计算，然后再倒序回来
        # 注意：pandas 默认计算的是 "超额峰度" (Excess Kurtosis)，即 峰度 - 3。
        # 为了更直观地展示，我们这里手动 +3，展示真实的峰度值。
        df['fwd_kurt_1y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_1Y, min_periods=TRADING_DAYS_1Y).kurt().iloc[::-1] + 3.0
        df['fwd_kurt_3y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_3Y, min_periods=TRADING_DAYS_3Y).kurt().iloc[::-1] + 3.0
        
        # 3. 绘图
        ax.plot(df['date'], df['fwd_kurt_1y'], label='买入后未来 1 年日收益率峰度', color='steelblue', alpha=0.7, linewidth=1.2)
        ax.plot(df['date'], df['fwd_kurt_3y'], label='买入后未来 3 年日收益率峰度', color='darkorange', alpha=0.9, linewidth=1.5)
        
        # 图表美化
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.set_ylabel("峰度 (Kurtosis)", fontsize=12)
        
        # 添加 峰度=3 的基准线 (标准正态分布)
        ax.axhline(3, color='red', linestyle='--', linewidth=1.2, alpha=0.8, label='标准正态分布峰度线 (Kurt=3)')
        
        # 优化图例位置，峰度图通常上方空间较大
        ax.legend(loc='upper right')
        ax.grid(True, linestyle=':', alpha=0.6)
        
        # 设置X轴格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
        
        # 由于峰度值可能极大，设置一个合理的Y轴上限，防止少数极端值压缩整体视图
        current_ylim = ax.get_ylim()
        if current_ylim[1] > 30:
            ax.set_ylim(bottom=0, top=30)

    # 完美的间距排版
    plt.tight_layout(rect=[0, 0.03, 1, 0.88])
    plt.subplots_adjust(hspace=0.4)
    
    plt.savefig("forward_kurtosis_comparison.png")
    print("\n✅ 图表已生成并保存为 forward_kurtosis_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_forward_kurtosis()