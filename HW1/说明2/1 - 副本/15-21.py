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
    
    # 核心计算：动态回撤 (Underwater Drawdown)
    # 计算逻辑：(当天点位 / 历史最高点位) - 1
    rolling_max = price_df.cummax()
    drawdowns_df = (price_df / rolling_max) - 1
    
    return drawdowns_df

# ==========================================
# 4. 绘图引擎 (15 到 21 严格递增)
# ==========================================
def generate_drawdown_charts(drawdowns_df):
    print("🚀 开始生成 15-21 号动态回撤可视化图表...")
    count = 15
    
    # 循环生成 6 张独立的动态回撤图
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label not in drawdowns_df.columns:
            continue

        plt.figure(figsize=(10, 6))
        # 乘以100转为百分比数值绘图
        plt.plot(drawdowns_df[label] * 100, color=info['color'], lw=2.5)
        # 绘制底部填充阴影，增加视觉层次感
        plt.fill_between(drawdowns_df.index, drawdowns_df[label] * 100, 0, 
                         color=info['color'], alpha=0.2)
        
        plt.title(f"{label} - 历史动态回撤表现 (2007-2025)")
        plt.ylabel("回撤幅度 (%)")
        
        # 格式化 Y 轴为百分比
        plt.gca().yaxis.set_major_formatter(mtick.PercentFormatter())
        # 让 Y 轴最高点留出一丝空隙 (2%)
        plt.ylim(top=2)
        
        idx_str = str(count).zfill(2)
        plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_{label}_动态回撤.png"), bbox_inches='tight')
        plt.close()
        
        print(f"✅ 已生成: {idx_str}_{label}_动态回撤.png")
        count += 1

    # 生成第 21 张：合并回撤对比图
    plt.figure(figsize=(12, 7))
    for key, info in ASSET_INFO.items():
        label = info['label']
        if label in drawdowns_df.columns:
            plt.plot(drawdowns_df[label] * 100, label=label, color=info['color'], lw=2.0)
            
    plt.title("各大类资产历史动态回撤对比 (2007-2025)")
    plt.ylabel("回撤幅度 (%)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.gca().yaxis.set_major_formatter(mtick.PercentFormatter())
    plt.ylim(top=2)
    
    idx_str = str(count).zfill(2)
    plt.savefig(os.path.join(OUTPUT_DIR, f"{idx_str}_All_各大类资产动态回撤对比.png"), bbox_inches='tight')
    plt.close()
    
    print("🎉 7张回撤图表已全部完美入库 charts 文件夹！")

# ==========================================
# 5. 回撤数据报表引擎 (2.xlsx)
# ==========================================
def generate_excel_report(drawdowns_df):
    print("🚀 开始生成第二份核心报表：年末动态回撤表...")
    
    # 提取每年年末最后一个交易日的回撤数据
    annual_dd = drawdowns_df.resample('YE').last()
    annual_dd.index = annual_dd.index.year
    annual_dd.index.name = "年份"
    
    # 构建指标说明表
    desc_df = pd.DataFrame({
        "指标名称": [
            "年份",
            "各项资产列的数据"
        ],
        "业务含义与计算逻辑": [
            "记录的日期为每年的最后一个交易日。",
            "计算公式：【(当年末收盘价 / 截止到当年末该资产诞生以来的历史最高价) - 1】。\n\n"
            "读数指南：\n"
            "1. 数值为 0.00% 时，说明该资产在这一年的年底刚好创下了历史新高（水面之上）。\n"
            "2. 数值为负数（如 -30%）时，说明这一年年底该资产还在“水下”，距离曾经的历史最高点还差 30% 的距离没有涨回去。"
        ]
    })
    
    # 写入 Excel
    excel_path = os.path.join(EXCEL_DIR, '2.xlsx')
    with pd.ExcelWriter(excel_path) as writer:
        annual_dd.to_excel(writer, sheet_name='各年年末动态回撤幅度')
        desc_df.to_excel(writer, sheet_name='回撤计算规则与解读', index=False)
            
    print(f"🎉 报表生成完成！数据已保存至: {excel_path}")

if __name__ == "__main__":
    dd_data = load_and_prepare_data()
    if dd_data is not None:
        generate_drawdown_charts(dd_data)
        generate_excel_report(dd_data)
        print("\n✨ 回撤专题任务 (图表15-21 + 报表2.xlsx) 已全部执行完毕！")