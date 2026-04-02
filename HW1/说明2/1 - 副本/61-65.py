import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from matplotlib.lines import Line2D

# ==========================================
# 1. 环境配置 (回归最纯净的无乱码配置)
# ==========================================
sns.set_theme(style="whitegrid", context="talk", palette="deep")
plt.rcParams['font.sans-serif'] = ['SimHei'] 
plt.rcParams['axes.unicode_minus'] = False 

DATA_DIR = os.path.join('data', 'standardized')
CHART_DIR = 'charts'
os.makedirs(CHART_DIR, exist_ok=True)

# ==========================================
# 2. 资产配置
# ==========================================
ASSET_INFO = {
    'hs300_price_std.csv': {'label': '沪深300(大盘价格)', 'color': '#1f77b4'},
    'hs300_tr_std.csv':    {'label': '沪深300(大盘全收益)', 'color': '#aec7e8'},
    'zz1000_price_std.csv':{'label': '中证1000(小盘价格)', 'color': '#2ca02c'},
    'zz1000_tr_std.csv':   {'label': '中证1000(小盘全收益)', 'color': '#98df8a'},
    'bond_std.csv':        {'label': '中证全债(债券)', 'color': '#d62728'},
    'money_std.csv':       {'label': '货币市场(现金)', 'color': '#ff7f0e'}
}

def main():
    print("🚀 正在加载数据并计算 1-15 年定投【累计总收入(绝对值)】数据...")
    
    data_map = {}
    for filename, info in ASSET_INFO.items():
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            df = pd.read_csv(path, index_col='date', parse_dates=True)
            data_map[info['label']] = df['close']
            
    if not data_map:
        print("❌ 找不到数据！请检查目录。")
        return
        
    df_all = pd.concat(data_map.values(), axis=1).ffill().dropna()
    df_all.columns = data_map.keys()
    
    # 预计算所有周期的累计价值
    val_data = {}
    for p in range(1, 16):
        val_data[p] = {}
        for name in df_all.columns:
            prices = df_all[name].values
            n_obs = len(prices)
            step = 252 
            results_val = np.full(n_obs, np.nan)
            
            for s_idx in range(n_obs - p * step):
                total_shares = 0
                for i in range(p):
                    # 每年投入 1.05^i 份资金买入份额
                    total_shares += (1.05**i) / prices[s_idx + i * step]
                
                # 期末总价值 = 最终价格 * 累计总份额
                results_val[s_idx] = prices[s_idx + p * step] * total_shares
                
            val_data[p][name] = pd.Series(results_val, index=df_all.index).dropna()

    print("📊 数据计算完成，开始生成 61-65 号【绝对金额】散点图...")
    
    markers = ['o', 's', '^'] 
    
    for k in range(1, 6):
        chart_num = 60 + k
        periods_in_group = [3*k - 2, 3*k - 1, 3*k]
        
        fig, ax = plt.subplots(figsize=(12, 8))
        legend_elements = [] 
        
        for idx, p in enumerate(periods_in_group):
            current_marker = markers[idx]
            # 计算该周期的本金投入总和，用于图例参考
            total_invested = sum(1.05**i for i in range(p)) 
            
            for asset_name, info in ASSET_INFO.items():
                label = info['label']
                if label not in val_data[p]: continue
                
                v_series = val_data[p][label]
                if v_series.empty: continue
                    
                mean_val = v_series.mean()
                std_val = v_series.std()
                
                # 绘制散点：横轴标准差，纵轴均值 (皆为绝对数值)
                ax.scatter(std_val, mean_val, 
                           color=info['color'], marker=current_marker, 
                           s=250, alpha=0.85, edgecolors='w', linewidth=1.5)
            
            legend_elements.append(Line2D([0], [0], marker=current_marker, color='w', 
                                          label=f"定投 {p} 年 (累计本金约 {total_invested:.1f})",
                                          markerfacecolor='gray', markersize=12))

        for asset_name, info in ASSET_INFO.items():
            legend_elements.append(Line2D([0], [0], marker='o', color='w', 
                                          label=info['label'],
                                          markerfacecolor=info['color'], markersize=12))

        # ----------------- 图表美化 (动态比例尺) -----------------
        ax.set_title(f"图表{chart_num}: 核心资产 {periods_in_group[0]}-{periods_in_group[-1]} 年期定投【累计总收入】分布", 
                     pad=15, fontweight='bold')
        ax.set_xlabel("期末累计总价值的标准差 (绝对金额风险)")
        ax.set_ylabel("期末累计总价值的均值 (绝对金额收益)")
        
        # ⚠️ 彻底取消百分比格式，使用原始数值显示
        # 坐标轴会自动根据数据 (15, 20, 30...) 进行动态调整
        
        ax.legend(handles=legend_elements, frameon=False, 
                  loc='center left', bbox_to_anchor=(1.02, 0.5), fontsize=10)
        
        plt.grid(True, linestyle='--', alpha=0.4)
        sns.despine()
        plt.tight_layout()
        filename = f"{chart_num}_All_定投{periods_in_group[0]}至{periods_in_group[-1]}年_总收入散点图.png"
        plt.savefig(os.path.join(CHART_DIR, filename), bbox_inches='tight')
        plt.close()
        
        print(f"✅ 已成功生成: {filename}")
        
    print("\n✨ 任务完成！现在的图表展示的是实打实的【最终拿到的总钱数】。")

if __name__ == "__main__":
    main()