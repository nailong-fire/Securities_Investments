import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import os
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D

# 尝试导入文字防重叠神器，如果没有安装，会提示
try:
    from adjustText import adjust_text
except ImportError:
    print("❌ 缺少关键防重叠库 adjustText。请在终端执行: pip install adjustText")
    exit()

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
# 2. 核心配置定义 (资产、时段、期限)
# ==========================================
ASSET_CONFIG = {
    'hs300_price_std.csv': {'label': '沪深300(价格)', 'color': '#1f77b4'},
    'hs300_tr_std.csv':    {'label': '沪深300(全收益)', 'color': '#aec7e8'},
    'zz1000_price_std.csv':{'label': '中证1000(价格)', 'color': '#2ca02c'},
    'zz1000_tr_std.csv':   {'label': '中证1000(全收益)', 'color': '#98df8a'},
    'bond_std.csv':        {'label': '中证全债', 'color': '#d62728'},
    'money_std.csv':       {'label': '货币市场', 'color': '#ff7f0e'}
}

# 时段配置 (分三个子阶段 + 整个宏观阶段)
PERIODS = [
    ("2007-2012", "2007-01-01", "2012-12-31", 'o'), # 圆形
    ("2013-2018", "2013-01-01", "2018-12-31", 's'), # 正方形
    ("2019-2025", "2019-01-01", "2025-12-31", '^'), # 三角形
    ("2007-2025 全期", "2007-01-01", "2025-12-31", 'D')  # 菱形
]

# 滚动持有天数维度
HORIZONS = {
    63: "1季度", 
    126: "半年", 
    252: "1年", 
    504: "2年", 
    1260: "5年", 
    2520: "10年"
}

# ==========================================
# 3. 核心导出函数
# ==========================================
def write_excel_with_desc(df, filename, sheet_name, desc_dict):
    excel_path = os.path.join(EXCEL_DIR, filename)
    desc_df = pd.DataFrame(list(desc_dict.items()), columns=["指标/内容", "业务含义与说明"])
    with pd.ExcelWriter(excel_path) as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        desc_df.to_excel(writer, sheet_name='数据说明', index=False)
    print(f"📊 已生成配套报表: {filename}")

# ==========================================
# 4. 主干逻辑
# ==========================================
def main():
    print("🚀 正在加载标准化数据并计算分时段散点...")
    df_list = []
    for filename, info in ASSET_CONFIG.items():
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            df = pd.read_csv(path, index_col='date', parse_dates=True)
            df.columns = [info['label']]
            df_list.append(df)
            
    df_price = pd.concat(df_list, axis=1).ffill().dropna()

    all_stats_records = [] # 用于收集所有要在 Excel 中展示的数据
    count = 40 # 顺延 39

    for N, period_name in HORIZONS.items():
        print(f"🎨 正在处理图表 {count}: {N}日({period_name})持有周期...")
        
        # 计算该期限下的滚动持有收益率
        df_fwd_ret = (df_price.shift(-N) / df_price) - 1
        
        # 对于 10 年期(2520天)，由于数据长度不够切割三个阶段，仅展示全周期
        current_periods = PERIODS if N != 2520 else [PERIODS[3]]
        
        fig, ax = plt.subplots(figsize=(14, 9))
        legend_elements = [] 
        texts_to_adjust = [] # 收集所有需要防重叠的文本标签
        
        for p_name, p_start, p_end, p_marker in current_periods:
            p_data = df_fwd_ret.loc[p_start:p_end].dropna()
            if len(p_data) == 0: continue
            
            # 为图例构造时段标签
            actual_start = p_data.index.min().date()
            actual_end = p_data.index.max().date()
            date_range_str = f"({actual_start} ~ {actual_end})"
            
            for asset_name, info in ASSET_CONFIG.items():
                label = info['label']
                if label not in p_data.columns: continue
                
                # 计算出当前时段的 Y(期望) 和 X(波动率)
                mean_ret = p_data[label].mean()
                std_ret = p_data[label].std()
                
                # 将数据存入列表，供最终导出 Excel 用
                all_stats_records.append({
                    "持有期限": f"{N}天 ({period_name})",
                    "时段": p_name,
                    "资产名称": label,
                    "年化波动率(X轴)%": std_ret * 100,
                    "平均收益率(Y轴)%": mean_ret * 100
                })
                
                # 在图表上打点
                ax.scatter(std_ret, mean_ret, 
                           color=info['color'], marker=p_marker, 
                           s=200, alpha=0.8, edgecolors='w', linewidth=1.5)
                
                # 构造要显示的文本：资产名 + [波动率%, 收益率%]
                text_label = f"{label}\n({std_ret*100:.1f}%, {mean_ret*100:.1f}%)"
                
                # 将文本对象收集起来，先不画死
                txt = ax.text(std_ret, mean_ret, text_label, 
                              fontsize=10, ha='center', va='center', color='#333333')
                texts_to_adjust.append(txt)
            
            # 添加时段形状图例
            legend_elements.append(Line2D([0], [0], marker=p_marker, color='w', 
                                          label=f"{p_name}\n{date_range_str}",
                                          markerfacecolor='gray', markersize=12))

        # 添加颜色与资产映射图例
        legend_elements.append(Line2D([0], [0], color='w', label=" ")) # 占位空行
        for asset_name, info in ASSET_CONFIG.items():
            legend_elements.append(Line2D([0], [0], marker='o', color='w', 
                                          label=info['label'],
                                          markerfacecolor=info['color'], markersize=12))

        # === 核心：调用智能防重叠算法 ===
        # 它会自动将聚集在一起的文字推开，并画一条细线指向对应的点
        adjust_text(texts_to_adjust, ax=ax, 
                    arrowprops=dict(arrowstyle='-', color='gray', lw=0.5))
        
        # 完善图表
        ax.set_title(f"图表{count}: 滚动持有 {period_name} 收益率：期望 vs. 波动率 (精准数值版)", pad=20)
        ax.set_xlabel("持有收益波动率 (风险，越右越危险)")
        ax.set_ylabel("平均持有收益率 (回报，越高越赚钱)")
        
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.0%}'))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.0%}'))
        
        # 绘制风险与收益为零的十字基准线
        ax.axhline(0, color='black', lw=1, alpha=0.3, ls='--')
        
        # 把图例强行挂在右边外面，免得遮挡内部文字
        ax.legend(handles=legend_elements, frameon=False, 
                  loc='center left', bbox_to_anchor=(1.02, 0.5), fontsize=11)
        
        plt.grid(True, linestyle='--', alpha=0.4)
        sns.despine()
        
        plt.savefig(os.path.join(CHART_DIR, f"{count}_All_{N}日精准数值散点图.png"), bbox_inches='tight')
        plt.close()
        print(f"✅ 生成完毕: 图表 {count}")
        count += 1

    # ==========================================
    # 5. 导出 Excel 表 10
    # ==========================================
    df_stats = pd.DataFrame(all_stats_records)
    
    # 对输出顺序排个版，让人看得舒服
    df_stats = df_stats.sort_values(by=["持有期限", "时段", "平均收益率(Y轴)%"], ascending=[True, True, False])
    
    write_excel_with_desc(
        df_stats, "10_分时段滚动收益率坐标数据.xlsx", "坐标点精准数值",
        {
            "表格结构": "记录了图表 40-45 中每一个散点的精确 X轴（风险）和 Y轴（收益）坐标百分比数值。",
            "解读方式": "同一时段内，谁的 Y 轴数值大（排在前面），谁的赚钱效应越好。对比 X 轴可以看到它承担了多少不确定性。"
        }
    )
    print("\n✨ 40-45 号图表及 10 号坐标数据宝典已全部生成完毕！")

if __name__ == "__main__":
    main()