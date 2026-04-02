import akshare as ak
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings

warnings.filterwarnings('ignore')

# 设置中文字体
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

def calculate_forward_mdd(price_array, window):
    """
    使用 Numpy 向量化加速计算：向前特定窗口期内的最大回撤
    逻辑：截取未来 window 天的数据，计算这期间的 谷值/峰值 - 1
    """
    n = len(price_array)
    mdds = np.full(n, np.nan) # 初始化空数组
    
    for i in range(n):
        if i + window > n:
            break # 剩余天数不足一个完整窗口，直接跳过
        
        # 截取未来一/三年的价格走势
        sub_prices = price_array[i : i+window]
        
        # 计算这期间的滚动最高价
        running_max = np.maximum.accumulate(sub_prices)
        
        # 计算回撤并取最深的那一次
        drawdowns = sub_prices / running_max - 1.0
        mdds[i] = drawdowns.min()
        
    return mdds

def plot_forward_mdd():
    indices = {
        "sh000016": "上证50 (大盘价值)",
        "sh000300": "沪深300 (大盘核心)",
        "sh000852": "中证1000 (小盘成长)"
    }
    
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    
    fig, axes = plt.subplots(3, 1, figsize=(14, 18), dpi=150)
    fig.suptitle("A股核心宽基指数：入场时点与未来持有期最大回撤的动态关系", fontsize=18, y=0.96)
    
    for ax, (symbol, name) in zip(axes, indices.items()):
        df = get_index_data(symbol)
        if df is None or df.empty:
            continue
            
        prices = df['close'].values
        
        # 调用我们自己写的高效算法
        df['fwd_mdd_1y'] = calculate_forward_mdd(prices, TRADING_DAYS_1Y)
        df['fwd_mdd_3y'] = calculate_forward_mdd(prices, TRADING_DAYS_3Y)
        
        # 绘图：注意回撤是负数，线越往下代表跌得越深
        ax.plot(df['date'], df['fwd_mdd_1y'], label='买入后未来 1 年内经历的最大回撤', color='steelblue', alpha=0.7, linewidth=1.2)
        ax.plot(df['date'], df['fwd_mdd_3y'], label='买入后未来 3 年内经历的最大回撤', color='darkorange', alpha=0.9, linewidth=1.5)
        
        # 图表美化
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.set_ylabel("最大回撤幅度", fontsize=12)
        
        # 添加 0 轴基准线和 -20% (技术性熊市) 警戒线
        ax.axhline(0, color='black', linewidth=1)
        ax.axhline(-0.2, color='red', linestyle='--', alpha=0.5, label='-20% 技术性熊市线')
        
        ax.legend(loc='lower right') # 回撤图的线都在下方，所以图例放右下角
        ax.grid(True, linestyle=':', alpha=0.6)
        
        # 设置X轴格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
        
        # 设置Y轴为百分比格式
        vals = ax.get_yticks()
        ax.set_yticklabels(['{:,.0%}'.format(x) for x in vals])

    # 间距排版
    plt.tight_layout(rect=[0, 0.03, 1, 0.88])
    plt.subplots_adjust(hspace=0.4)
    
    plt.savefig("forward_mdd_comparison.png")
    print("\n✅ 图表已生成并保存为 forward_mdd_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_forward_mdd()