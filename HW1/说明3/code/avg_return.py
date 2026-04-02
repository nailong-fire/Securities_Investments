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
    """使用 akshare 获取指数数据"""
    print(f"正在拉取 {symbol} 数据...")
    try:
        df = ak.stock_zh_index_daily(symbol=symbol)
        df['date'] = pd.to_datetime(df['date'])
        df = df[df['date'] >= start_date].sort_values('date').reset_index(drop=True)
        return df[['date', 'close']]
    except Exception as e:
        print(f"获取 {symbol} 失败: {e}")
        return None

def plot_forward_returns():
    # 指数代码映射：上证50, 沪深300, 中证1000
    indices = {
        "sh000016": "上证50 (大盘价值)",
        "sh000300": "沪深300 (大盘核心)",
        "sh000852": "中证1000 (小盘成长)"
    }
    
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    
    # 创建一个 3 行 1 列的画布
    fig, axes = plt.subplots(3, 1, figsize=(14, 18), dpi=150)
    fig.suptitle("A股核心宽基指数：入场时点与持有期收益率的动态关系", fontsize=18, y=0.96)
    
    for ax, (symbol, name) in zip(axes, indices.items()):
        df = get_index_data(symbol)
        if df is None or df.empty:
            continue
            
        # 核心逻辑：计算“向前”收益率。
        # 横轴是“投资开始时间点”，所以收益率等于 (未来的价格 / 今天的价格) - 1
        df['forward_ret_1y'] = df['close'].shift(-TRADING_DAYS_1Y) / df['close'] - 1.0
        # 3年期作年化处理
        df['forward_ret_3y_ann'] = (df['close'].shift(-TRADING_DAYS_3Y) / df['close']) ** (1/3) - 1.0
        
        # 绘图
        ax.plot(df['date'], df['forward_ret_1y'], label='买入并持有 1 年收益率', color='steelblue', alpha=0.7, linewidth=1.2)
        ax.plot(df['date'], df['forward_ret_3y_ann'], label='买入并持有 3 年 (年化收益率)', color='darkorange', alpha=0.9, linewidth=1.5)
        
        # 添加 y=0 的盈亏平衡线
        ax.axhline(0, color='red', linestyle='--', linewidth=1)
        
        # 图表美化
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.set_ylabel("持有期收益率", fontsize=12)
        ax.legend(loc='upper left')
        ax.grid(True, linestyle=':', alpha=0.6)
        
        # 设置X轴格式为年份
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.xaxis.set_major_locator(mdates.YearLocator(2)) # 每2年显示一个刻度
        
        # 将Y轴转化为百分比显示
        vals = ax.get_yticks()
        ax.set_yticklabels(['{:,.0%}'.format(x) for x in vals])

    # 修改为：
    plt.tight_layout(rect=[0, 0.03, 1, 0.88])
    plt.subplots_adjust(hspace=0.4)

    plt.savefig("forward_returns_comparison.png")
    print("\n✅ 图表已生成并保存为 forward_returns_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_forward_returns()