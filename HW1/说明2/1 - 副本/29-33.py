import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

# ==========================================
# 1. 环境配置与中文字体（完美复刻经典风格）
# ==========================================
sns.set_theme(style="whitegrid", context="talk", palette="deep")
plt.rcParams['font.sans-serif'] = ['SimHei'] 
plt.rcParams['axes.unicode_minus'] = False 

DATA_DIR = 'data/standardized'
CHART_DIR = 'charts'
EXCEL_DIR = 'results'

for d in [CHART_DIR, EXCEL_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. 资产配置信息定义 (统一 6 大核心资产)
# ==========================================
ASSET_INFO = {
    'hs300_price_std.csv': {'label': '沪深300(大盘价格)', 'color': '#1f77b4'},
    'hs300_tr_std.csv':    {'label': '沪深300(大盘全收益)', 'color': '#aec7e8'},
    'zz1000_price_std.csv':{'label': '中证1000(小盘价格)', 'color': '#2ca02c'},
    'zz1000_tr_std.csv':   {'label': '中证1000(小盘全收益)', 'color': '#98df8a'},
    'bond_std.csv':        {'label': '中证全债(债券)', 'color': '#d62728'},
    'money_std.csv':       {'label': '货币市场(现金)', 'color': '#ff7f0e'}
}

# ==========================================
# 3. 核心功能集成：带说明页的 Excel 导出器
# ==========================================
def write_excel_with_desc(df, filename, sheet_name, desc_dict):
    """通用的带说明页的 Excel 导出器"""
    excel_path = os.path.join(EXCEL_DIR, filename)
    desc_df = pd.DataFrame(list(desc_dict.items()), columns=["指标/内容", "业务含义与说明"])
    
    with pd.ExcelWriter(excel_path) as writer:
        df.to_excel(writer, sheet_name=sheet_name)
        desc_df.to_excel(writer, sheet_name='数据说明', index=False)
    print(f"📊 已生成配套报表: {filename}")

def main():
    print("🚀 正在加载数据并准备生成 29-33 号进阶图表...")
    
    df_list = []
    for filename, info in ASSET_INFO.items():
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            df = pd.read_csv(path, index_col='date', parse_dates=True)
            df.columns = [info['label']]
            df_list.append(df)
            
    df_price = pd.concat(df_list, axis=1).ffill().dropna()
    returns_daily = df_price.pct_change().dropna()
    
    # ---------------------------------------------------------
    # 图表 29 & Excel 4: 年度收益率对比
    # ---------------------------------------------------------
    annual_returns = df_price.resample('YE').last().pct_change().dropna()
    annual_returns.index = annual_returns.index.year
    annual_returns.index.name = "年份"
    
    fig, ax = plt.subplots(figsize=(14, 7))
    annual_returns.plot(kind='bar', ax=ax, color=[ASSET_INFO[f]['color'] for f in ASSET_INFO.keys()], width=0.85)
    ax.set_title("图表29: 各大类资产年度收益率对比 (2008-2025)")
    ax.set_ylabel("年度收益率 (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=45)
    plt.savefig(os.path.join(CHART_DIR, "29_All_年度收益率柱状图.png"), bbox_inches='tight')
    plt.close()
    
    write_excel_with_desc(
        annual_returns, "4_年度收益率明细.xlsx", "各年收益率(小数)",
        {"年度收益率": "每一年最后一个交易日相较于上一年最后一个交易日的净值增长率。图表29的基础数据。"}
    )

    # ---------------------------------------------------------
    # 图表 30 & Excel 5: 相关性热力图
    # ---------------------------------------------------------
    corr_matrix = returns_daily.corr()
    
    plt.figure(figsize=(12, 10))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, fmt=".2f", 
                square=True, linewidths=.5, cbar_kws={"shrink": .8})
    plt.title("图表30: 四大核心资产收益率相关性矩阵", pad=20)
    plt.savefig(os.path.join(CHART_DIR, "30_All_相关性热力图.png"), bbox_inches='tight')
    plt.close()
    
    write_excel_with_desc(
        corr_matrix, "5_资产相关性矩阵.xlsx", "皮尔逊相关系数",
        {"相关系数 (Correlation)": "反映两类资产波动的同步程度。越接近 1 说明越同涨同跌，越接近 0 甚至负数，说明对冲分散风险的效果越好（如股与债）。图表30的基础数据。"}
    )

    # ---------------------------------------------------------
    # 图表 31 & Excel 6: 风险-收益散点图
    # ---------------------------------------------------------
    years = (df_price.index[-1] - df_price.index[0]).days / 365.25
    cagr = (df_price.iloc[-1] / df_price.iloc[0])**(1/years) - 1
    vol = returns_daily.std() * np.sqrt(252)
    
    risk_return_df = pd.DataFrame({'年化收益率(CAGR)': cagr, '年化波动率(风险)': vol})
    risk_return_df.index.name = "资产名称"
    
    fig, ax = plt.subplots(figsize=(12, 8))
    for name in risk_return_df.index:
        color = next(info['color'] for info in ASSET_INFO.values() if info['label'] == name)
        ax.scatter(vol[name], cagr[name], color=color, s=400, edgecolors='black', alpha=0.9)
        ax.text(vol[name]+0.005, cagr[name], name, fontsize=12, verticalalignment='center')
        
    ax.set_title("图表31: 2007-2025 核心资产风险-收益散点分布")
    ax.set_xlabel("年化波动率 (横轴：风险越向右越大)")
    ax.set_ylabel("年化收益率 (纵轴：收益越向上越高)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    plt.savefig(os.path.join(CHART_DIR, "31_All_风险收益散点图.png"), bbox_inches='tight')
    plt.close()
    
    write_excel_with_desc(
        risk_return_df, "6_风险与收益特征分布.xlsx", "风险收益指标",
        {
            "横轴：年化波动率": "计算方法：日均收益率的标准差 × √252。数值越大代表投资体验越刺激，心脏考验越大。",
            "纵轴：年化收益率(CAGR)": "计算方法：真正的复合增长率。散点图（图表31）左上角的资产最完美（低风险高收益），右下角的最差。"
        }
    )

    # ---------------------------------------------------------
    # 图表 32 & Excel 7: 滚动年化波动率
    # ---------------------------------------------------------
    rolling_vol = returns_daily.rolling(window=252).std() * np.sqrt(252)
    rolling_vol = rolling_vol.dropna()
    rolling_vol.index.name = "日期"
    
    fig, ax = plt.subplots(figsize=(14, 7))
    for name in rolling_vol.columns:
        color = next(info['color'] for info in ASSET_INFO.values() if info['label'] == name)
        ax.plot(rolling_vol[name], label=name, color=color, lw=2.0)
        
    ax.set_title("图表32: 核心资产 252日(1年) 滚动年化波动率走势")
    ax.set_ylabel("滚动年化波动率 (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.savefig(os.path.join(CHART_DIR, "32_All_滚动波动率.png"), bbox_inches='tight')
    plt.close()
    
    write_excel_with_desc(
        rolling_vol.resample('ME').last(), "7_滚动年化波动率走势(月末采样).xlsx", "月度滚动波动率",
        {"滚动波动率": "反映资产在过去一整年（252个交易日）里的剧烈震荡程度。高峰期通常对应市场极度恐慌或狂热的阶段（图表32）。"}
    )

    # ---------------------------------------------------------
    # 图表 33 & Excel 8: 每日收益率概率分布统计
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 7))
    for name in returns_daily.columns:
        color = next(info['color'] for info in ASSET_INFO.values() if info['label'] == name)
        sns.kdeplot(returns_daily[name], label=name, color=color, lw=2.5, ax=ax, fill=True, alpha=0.1)
        
    ax.set_title("图表33: 每日收益率概率分布图 (KDE)")
    ax.set_xlabel("单日涨跌幅 (%)")
    ax.set_ylabel("出现频率 (密度)")
    ax.set_xlim(-0.08, 0.08) # 聚焦在正负8%以内
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.savefig(os.path.join(CHART_DIR, "33_All_收益率密度分布.png"), bbox_inches='tight')
    plt.close()
    
    stats_dist = pd.DataFrame({
        '平均单日收益': returns_daily.mean(),
        '单日最惨跌幅': returns_daily.min(),
        '单日最高涨幅': returns_daily.max(),
        '盈利天数占比': (returns_daily > 0).mean()
    })
    stats_dist.index.name = "资产名称"
    
    write_excel_with_desc(
        stats_dist, "8_每日收益概率分布统计.xlsx", "分布特征数据",
        {"图表33 补充数据": "直接导出每天的收益率意义不大，这里为你统计了极端值和胜率。你可以根据这些数据在报告中论证黑天鹅事件（最惨跌幅）和日常胜率的特征。"}
    )

    print("✨ 图表 29-33 及其配套的 Excel 4-8 已全部完成，请检查 charts 和 results 文件夹！")

if __name__ == "__main__":
    main()