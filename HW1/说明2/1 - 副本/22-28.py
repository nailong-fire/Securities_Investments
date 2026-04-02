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
OUTPUT_DIR = 'charts'
EXCEL_DIR = 'results'

for d in [OUTPUT_DIR, EXCEL_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. 资产配置信息定义 (6个核心资产)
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
# 3. 读取数据与核心计算 (最大回撤阶梯)
# ==========================================
def load_and_calculate_mdd():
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
        return None
        
    price_df = pd.concat(df_list, axis=1).ffill().dropna()
    
    # --- 核心逻辑 ---
    # 1. 每日动态回撤: (当天值 / 历史最高值) - 1
    daily_drawdown = (price_df / price_df.cummax()) - 1
    # 2. 最大回撤阶梯: 截止到当天的每日回撤的最小值 (cummin)
    mdd_running = daily_drawdown.cummin()
    
    return mdd_running

# ==========================================
# 4. 绘图引擎 (22 到 28 严格递增)
# ==========================================
def generate_mdd_charts(mdd_df):
    print("🚀 开始生成 22-28 号【最大回撤】阶梯图表...")
    count = 22
    
    # 循环生成 6 张独立的阶梯图
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label not in mdd_df.columns:
            continue

        plt.figure(figsize=(10, 6))
        # 使用 step 绘图完美体现阶梯感 (where='post')
        plt.step(mdd_df.index, mdd_df[label] * 100, where='post', color=info['color'], lw=2.5)
        # 填充底部阴影 (同样使用 step 模式对齐)
        plt.fill_between(mdd_df.index, mdd_df[label] * 100, 0, step='post', 
                         color=info['color'], alpha=0.2)
        
        plt.title(f"{label} - 历史极端【最大回撤】阶梯表现 (2007-2025)")
        plt.ylabel("最大回撤幅度 (%)")
        
        plt.gca().yaxis.set_major_formatter(mtick.PercentFormatter())
        plt.ylim(top=2)
        
        idx_str = str(count).zfill(2)
        plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_{label}_最大回撤阶梯.png"), bbox_inches='tight')
        plt.close()
        
        print(f"✅ 已生成: {idx_str}_{label}_最大回撤阶梯.png")
        count += 1

    # 生成第 28 张：合并阶梯对比图
    plt.figure(figsize=(12, 7))
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label in mdd_df.columns:
            plt.step(mdd_df.index, mdd_df[label] * 100, where='post', 
                     label=label, color=info['color'], lw=2.0)
            
    plt.title("各大类资产历史极端【最大回撤】阶梯对比 (2007-2025)")
    plt.ylabel("最大回撤幅度 (%)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.gca().yaxis.set_major_formatter(mtick.PercentFormatter())
    plt.ylim(top=2)
    
    idx_str = str(count).zfill(2)
    plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_All_各大类资产最大回撤对比.png"), bbox_inches='tight')
    plt.close()
    
    print("🎉 7张【最大回撤】阶梯图表已全部入库 charts 文件夹！")

# ==========================================
# 5. 【最大回撤】专属数据报表引擎 (3.xlsx)
# ==========================================
def generate_excel_report(mdd_df):
    print("🚀 开始生成第三份核心报表：年末【最大回撤】阶梯表...")
    
    # 提取每年年末的阶梯底部值，并转化为百分比
    annual_mdd = mdd_df.resample('YE').last() * 100
    annual_mdd.index = annual_mdd.index.year
    annual_mdd.index.name = "年份"
    
    # 构建指标说明表，强烈标注这是最大回撤
    desc_df = pd.DataFrame({
        "指标名称": [
            "年份",
            "各项资产列的数据 (最大回撤%)"
        ],
        "业务含义与计算逻辑": [
            "记录的日期为每年的最后一个交易日。",
            "⚠️ 注意：这是【最大回撤（Maximum Drawdown）】数据！\n"
            "计算公式：截止到当年年末，该资产历史上出现过的最严重的一次下跌百分比。\n\n"
            "读数指南：\n"
            "1. 数值只会越来越深（越负），或者保持不变（走平的阶梯）。\n"
            "2. 比如某年显示 -72%，意味着截止到那一年，这个资产经历过的最惨痛暴跌是亏损 72%。这反映了该资产在极端情况下的风险底线。"
        ]
    })
    
    # 写入 Excel
    excel_path = os.path.join(EXCEL_DIR, '3.xlsx')
    with pd.ExcelWriter(excel_path) as writer:
        # Sheet名字也清晰标注是最大回撤
        annual_mdd.to_excel(writer, sheet_name='各年年末【最大回撤】(%)')
        desc_df.to_excel(writer, sheet_name='【最大回撤】数据说明', index=False)
            
    print(f"🎉 报表生成完成！明确标注了最大回撤的数据已保存至: {excel_path}")

if __name__ == "__main__":
    mdd_data = load_and_calculate_mdd()
    if mdd_data is not None:
        generate_mdd_charts(mdd_data)
        generate_excel_report(mdd_data)
        print("\n✨ 【最大回撤】专题任务 (图表22-28 + 报表3.xlsx) 已全部执行完毕！")