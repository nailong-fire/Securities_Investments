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

def plot_forward_sharpe():
    indices = {
        "sh000016": "上证50 (大盘价值)",
        "sh000300": "沪深300 (大盘核心)",
        "sh000852": "中证1000 (小盘成长)"
    }
    
    TRADING_DAYS_1Y = 250
    TRADING_DAYS_3Y = 750
    RISK_FREE_RATE = 0.02  # 假设无风险利率为 2%
    
    fig, axes = plt.subplots(3, 1, figsize=(14, 18), dpi=150)
    fig.suptitle("A股核心宽基指数：入场时点与未来持有期夏普比率的动态关系", fontsize=18, y=0.96)
    
    for ax, (symbol, name) in zip(axes, indices.items()):
        df = get_index_data(symbol)
        if df is None or df.empty:
            continue
            
        # 1. 计算分子：向前收益率 (1年期绝对收益即年化，3年期需开3次方年化)
        df['fwd_ret_1y'] = df['close'].shift(-TRADING_DAYS_1Y) / df['close'] - 1.0
        df['fwd_ret_3y_ann'] = (df['close'].shift(-TRADING_DAYS_3Y) / df['close']) ** (1/3) - 1.0
        
        # 2. 计算分母：向前年化波动率
        df['daily_ret'] = df['close'].pct_change()
        df['fwd_vol_1y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_1Y, min_periods=TRADING_DAYS_1Y).std().iloc[::-1] * np.sqrt(250)
        df['fwd_vol_3y'] = df['daily_ret'].iloc[::-1].rolling(window=TRADING_DAYS_3Y, min_periods=TRADING_DAYS_3Y).std().iloc[::-1] * np.sqrt(250)
        
        # 3. 计算夏普比率: (预期收益率 - 无风险利率) / 年化波动率
        df['fwd_sharpe_1y'] = (df['fwd_ret_1y'] - RISK_FREE_RATE) / df['fwd_vol_1y']
        df['fwd_sharpe_3y'] = (df['fwd_ret_3y_ann'] - RISK_FREE_RATE) / df['fwd_vol_3y']
        
        # 4. 绘图
        ax.plot(df['date'], df['fwd_sharpe_1y'], label='买入后未来 1 年夏普比率', color='steelblue', alpha=0.7, linewidth=1.2)
        ax.plot(df['date'], df['fwd_sharpe_3y'], label='买入后未来 3 年夏普比率 (年化)', color='darkorange', alpha=0.9, linewidth=1.5)
        
        # 图表美化
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.set_ylabel("夏普比率 (Sharpe Ratio)", fontsize=12)
        
        # 添加 0 轴基准线 (夏普<0意味着连无风险的银行理财都没跑赢)
        ax.axhline(0, color='red', linestyle='--', linewidth=1.2, alpha=0.8, label='盈亏平衡线 (Sharpe=0)')
        
        ax.legend(loc='upper right')
        ax.grid(True, linestyle=':', alpha=0.6)
        
        # 设置X轴格式
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.xaxis.set_major_locator(mdates.YearLocator(2))

    # 完美的间距排版
    plt.tight_layout(rect=[0, 0.03, 1, 0.88])
    plt.subplots_adjust(hspace=0.4)
    
    plt.savefig("forward_sharpe_comparison.png")
    print("\n✅ 图表已生成并保存为 forward_sharpe_comparison.png")
    plt.show()

if __name__ == "__main__":
    plot_forward_sharpe()