import akshare as ak
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings

warnings.filterwarnings('ignore')

# 设置中文字体，防止图表中的中文显示为方块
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

def plot_forward_var():
    indices = {
        "sh000016": "上证50 (大盘价值)",
        "sh000300": "沪深300 (大盘核心)",
        "sh000852": "中证1000 (小盘成长)"
    }
    
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    
    fig, axes = plt.subplots(3, 1, figsize=(14, 18), dpi=150)
    fig.suptitle("A股核心宽基指数：入场时点与未来持有期 95% 风险价值 (VaR) 的动态关系", fontsize=18, y=0.96)
    
    for ax, (symbol, name) in zip(axes, indices.items()):
        df = get_index_data(symbol)
        if df is None or df.empty:
            continue
            
        # 1. 计算每日的简单收益率
        df['daily_ret'] = df['close'].pct_change()
        
        # 2. 向前计算滚动 5% 分位数 (即单日 95% VaR)
        # 逻辑：取未来 250天/750天 的单日收益率，找到从小到大排在 5% 位置的值。
        df['fwd_var_1y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_1Y, min_periods=TRADING_DAYS_1Y).quantile(0.05).iloc[::-1]
        df['fwd_var_3y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_3Y, min_periods=TRADING_DAYS_3Y).quantile(0.05).iloc[::-1]
        
        # 3. 绘图 (VaR 通常为负值，代表预期最大损失的底线)
        ax.plot(df['date'], df['fwd_var_1y'], label='买入后未来 1 年内的单日 95% VaR', color='steelblue', alpha=0.7, linewidth=1.2)
        ax.plot(df['date'], df['fwd_var_3y'], label='买入后未来 3 年内的单日 95% VaR', color='darkorange', alpha=0.9, linewidth=1.5)
        
        # 图表美化
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.set_ylabel("单日 95% VaR (底线跌幅)", fontsize=12)
        
        # 添加 0 轴基准线
        ax.axhline(0, color='black', linewidth=1)
        
        # 优化图例位置，VaR是负值，线条在下方，图例放在右上角不遮挡
        ax.legend(loc='upper right')
        ax.grid(True, linestyle=':', alpha=0.6)
        
        # 设置X轴格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
        
        # 将Y轴转化为百分比显示
        vals = ax.get_yticks()
        ax.set_yticklabels(['{:,.1%}'.format(x) for x in vals])

    # 完美的间距排版
    plt.tight_layout(rect=[0, 0.03, 1, 0.88])
    plt.subplots_adjust(hspace=0.4)
    
    plt.savefig("forward_var_comparison.png")
    print("\n✅ 图表已生成并保存为 forward_var_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_forward_var()