import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# 1. 环境配置与中文字体（完美复刻经典风格）
# ==========================================
sns.set_theme(style="whitegrid", context="talk", palette="deep")

plt.rcParams['font.sans-serif'] = ['SimHei'] 
plt.rcParams['axes.unicode_minus'] = False 

DATA_DIR = 'data/standardized'
OUTPUT_DIR = 'charts'
EXCEL_DIR = 'results'

for d in [OUTPUT_DIR, EXCEL_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. 资产配置信息定义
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
# 3. 读取与处理数据
# ==========================================
def load_and_prepare_data():
    df_list = []
    for filename, info in ASSET_INFO.items():
        filepath = os.path.join(DATA_DIR, filename)
        if not os.path.exists(filepath):
            print(f"❌ 找不到文件: {filepath}")
            continue
        
        df = pd.read_csv(filepath, index_col='date', parse_dates=True)
        df.columns = [info['label']]
        df_list.append(df)
    
    if not df_list:
        return None, None
        
    price_df = pd.concat(df_list, axis=1).ffill().dropna()
    nv_df = price_df / price_df.iloc[0] # 计算起点为 1.0 的净值
    
    return price_df, nv_df

# ==========================================
# 4. 绘图引擎 (01 到 14 严格递增)
# ==========================================
def generate_all_charts(price_df, nv_df):
    print("🚀 开始生成 14 张可视化图表...")
    count = 1
    
    # 循环生成 12 张独立图
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label not in price_df.columns:
            continue

        # 价格图 (单数)
        plt.figure(figsize=(10, 6))
        price_df[label].plot(color=info['color'], lw=2.5)
        plt.title(f"{label} - 历史点位走势 (2007-2025)")
        
        idx_str = str(count).zfill(2)
        plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_{label}_价格.png"), bbox_inches='tight')
        plt.close()
        count += 1

        # 净值图 (双数)
        plt.figure(figsize=(10, 6))
        nv_df[label].plot(color=info['color'], lw=2.5)
        plt.title(f"{label} - 累计净值 (起点=1.0)")
        
        idx_str = str(count).zfill(2)
        plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_{label}_净值.png"), bbox_inches='tight')
        plt.close()
        count += 1
        print(f"✅ 已生成: {label} (价格与净值图)")

    # 13. 合并价格对比图 (对数坐标)
    plt.figure(figsize=(12, 7))
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label in price_df.columns:
            price_df[label].plot(label=label, color=info['color'], lw=2.0)
            
    plt.yscale('log') 
    plt.title("各大类资产收盘价对比 (2007-2025, 对数坐标)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.savefig(os.path.join(OUTPUT_DIR, "13_All_各大类资产收盘价对比.png"), bbox_inches='tight')
    plt.close()

    # 14. 合并净值对比图
    plt.figure(figsize=(12, 7))
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label in nv_df.columns:
            nv_df[label].plot(label=label, color=info['color'], lw=2.5)
            
    plt.title("各大类资产累计净值财富对比 (2007-2025)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.savefig(os.path.join(OUTPUT_DIR, "14_All_各大类资产累计净值对比.png"), bbox_inches='tight')
    plt.close()
    print("🎉 14张图表已全部存入 charts 文件夹！")

# ==========================================
# 5. 超详尽的数据报表引擎 (1.xlsx)
# ==========================================
def generate_excel_report(price_df):
    print("🚀 开始计算统计指标并生成详尽的 Excel 报表...")
    
    # 1. 计算年度收益率 (每年末点位对比)
    annual_prices = price_df.resample('YE').last()
    annual_returns = annual_prices.pct_change().dropna()
    annual_returns.index = annual_returns.index.year
    annual_returns.index.name = "年份" # 明确表头
    
    # 2. 计算核心统计指标 (期望、年化、标准差)
    stats = {}
    daily_returns = price_df.pct_change().dropna()
    years = (price_df.index[-1] - price_df.index[0]).days / 365.25
    
    for asset in price_df.columns:
        ret = daily_returns[asset]
        stats[asset] = {
            '期望收益率 (均值化)': ret.mean() * 252,               # 算术平均期望
            '年化收益率 (CAGR)': (price_df[asset].iloc[-1] / price_df[asset].iloc[0]) ** (1/years) - 1, # 复利年化
            '标准差 (年化风险)': ret.std() * np.sqrt(252),         # 波动率
            '累计总收益率': (price_df[asset].iloc[-1] / price_df[asset].iloc[0]) - 1, # 总涨幅
            '最大回撤幅度': ((price_df[asset] / price_df[asset].cummax()) - 1).min()  # 风控核心指标
        }
    
    # 转置表格，使行是“资产名称”，列是“各个指标”
    stats_df = pd.DataFrame(stats).T
    stats_df.index.name = "资产名称" # 明确表头
    
    # 3. 制作“指标说明字典”
    desc_df = pd.DataFrame({
        "指标列名": [
            "期望收益率 (均值化)", 
            "年化收益率 (CAGR)", 
            "标准差 (年化风险)", 
            "累计总收益率", 
            "最大回撤幅度",
            "年度收益率 (另一张Sheet)"
        ],
        "业务与公式说明": [
            "即【日均收益率 × 252】。代表平均意义上的理论单利年回报。因波动损耗，它永远高于复利CAGR。",
            "即【(期末/期初)^(1/年数) - 1】。也就是真正的复合增长率，定投和长期持有的核心参考指标。",
            "即【日收益率标准差 × √252】。用来衡量该资产的风险水平，数值越大说明暴涨暴跌越厉害。",
            "即【(期末净值 / 期初净值) - 1】。这18年多时间里，不加仓的情况下本金总共赚了多少倍。",
            "该资产在历史上出现过的最严重的一次“从最高点跌到最低点”的下跌百分比。",
            "取每年最后一个交易日，计算相比上一年的涨幅。用于观察资产在不同年份的牛熊周期规律。"
        ]
    })
    
    # 4. 格式化输出到 Excel (移除了 xlsxwriter 依赖)
    excel_path = os.path.join(EXCEL_DIR, '1.xlsx')
    with pd.ExcelWriter(excel_path) as writer:
        stats_df.to_excel(writer, sheet_name='核心统计指标')
        annual_returns.to_excel(writer, sheet_name='各年收益率明细')
        desc_df.to_excel(writer, sheet_name='数据指标详细说明', index=False)
            
    print(f"🎉 报表生成完成！已完美标注所有指标，保存至: {excel_path}")

if __name__ == "__main__":
    p_data, n_data = load_and_prepare_data()
    if p_data is not None:
        generate_all_charts(p_data, n_data)
        generate_excel_report(p_data)
        print("\n✨ 所有任务执行完毕！")