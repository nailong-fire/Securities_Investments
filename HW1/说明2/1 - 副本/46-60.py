import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import os

# ==========================================
# 1. 字体与环境配置 (回归最初的完美无乱码配置)
# ==========================================
sns.set_theme(style="whitegrid", context="talk", palette="deep")

# Windows 下解决中文显示问题的最经典、最有效设置
plt.rcParams['font.sans-serif'] = ['SimHei'] 
plt.rcParams['axes.unicode_minus'] = False 

DATA_DIR = 'data/standardized'
CHART_DIR = 'charts'
EXCEL_DIR = 'results'

for d in [CHART_DIR, EXCEL_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. 统一 6 大核心资产配置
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
# 3. 核心写入 Excel 函数
# ==========================================
def write_excel_with_desc(df_mean, df_std, df_win, filename, desc_dict):
    excel_path = os.path.join(EXCEL_DIR, filename)
    desc_df = pd.DataFrame(list(desc_dict.items()), columns=["指标/内容", "业务含义与说明"])
    with pd.ExcelWriter(excel_path) as writer:
        df_mean.to_excel(writer, sheet_name='定投平均累计价值(总收入)')
        df_std.to_excel(writer, sheet_name='累计价值标准差(波动风险)')
        df_win.to_excel(writer, sheet_name='跑赢债券概率(%)')
        desc_df.to_excel(writer, sheet_name='数据说明', index=False)
    print(f"📊 已生成无乱码配套报表: {filename}")

# ==========================================
# 4. 主干逻辑 (定投回测与画图)
# ==========================================
def main():
    print("🚀 正在加载数据并计算 k-阶段 定投绝对价值曲线 (防乱码版)...")
    
    # 读取数据
    data_map = {}
    for filename, info in ASSET_INFO.items():
        path = os.path.join(DATA_DIR, filename)
        if os.path.exists(path):
            df = pd.read_csv(path, index_col='date', parse_dates=True)
            data_map[info['label']] = df['close']
            
    df_all = pd.concat(data_map.values(), axis=1).ffill().dropna()
    df_all.columns = data_map.keys()
    
    stats_mean = {}
    stats_std = {}
    stats_win = {}
    bond_label = '中证全债(债券)'

    # 扩展 k 从 1 到 15
    for k in range(1, 16):
        chart_num = 45 + k  # 顺延图表编号，46 到 60
        print(f"🎨 正在处理图表 {chart_num}: {k} 年期定投模型...")
        
        plt.figure(figsize=(12, 6))
        
        dict_val_k = {} # 暂存该 k 阶段下各资产的绝对价值
        total_invested = sum(1.05**i for i in range(k)) # 理论总投入份额
        
        for name in df_all.columns:
            prices = df_all[name].values
            n_obs = len(prices)
            step = 252 # 假设每年 252 个交易日进行一次定投
            results_val = np.full(n_obs, np.nan)
            
            # 计算 V(s, k) 绝对价值
            for s_idx in range(n_obs - k * step):
                total_shares = 0
                for i in range(k):
                    total_shares += (1.05**i) / prices[s_idx + i * step]
                
                final_value = prices[s_idx + k * step] * total_shares
                results_val[s_idx] = final_value
            
            res_val_series = pd.Series(results_val, index=df_all.index).dropna()
            dict_val_k[name] = res_val_series
            
            if not res_val_series.empty:
                color = next(info['color'] for info in ASSET_INFO.values() if info['label'] == name)
                plt.plot(res_val_series, label=name, color=color, lw=2.0)

        # ----------------- 数据统计录入 (回归绝对价值) -----------------
        col_name = f"定投{k}期(年)"
        # 1. 计算均值和标准差 (绝对数值)
        stats_mean[col_name] = {name: val_series.mean() for name, val_series in dict_val_k.items()}
        stats_std[col_name] = {name: val_series.std() for name, val_series in dict_val_k.items()}
        
        # 2. 计算跑赢债券的概率
        win_dict = {}
        for name, val_series in dict_val_k.items():
            if name == bond_label:
                win_dict[name] = np.nan
            else:
                win_rate = (val_series > dict_val_k[bond_label]).mean() * 100
                win_dict[name] = win_rate
        stats_win[col_name] = win_dict

        # ----------------- 图表美化与保存 -----------------
        plt.title(f"图表{chart_num}: k={k} 定投累计总价值随起始日(s)变化曲线", pad=15)
        plt.xlabel("定投首笔买入日期 (s)")
        
        y_label = f"期末累计总收入 (总投入本金约为 {total_invested:.2f} 份)"
        if k >= 6:
            plt.yscale('log')
            y_label = f"期末总收入 (对数坐标, 总投入约为 {total_invested:.2f} 份)"
        plt.ylabel(y_label)

        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, linestyle='--', alpha=0.4)
        sns.despine()
        plt.tight_layout()
        plt.savefig(os.path.join(CHART_DIR, f"{chart_num}_All_k{k}定投累计价值.png"), bbox_inches='tight')
        plt.close()
        
    # ==========================================
    # 5. 导出 Excel 表 11
    # ==========================================
    df_mean = pd.DataFrame(stats_mean)
    df_std = pd.DataFrame(stats_std)
    df_win = pd.DataFrame(stats_win)
    
    for df in [df_mean, df_std, df_win]:
        df.index.name = "资产名称"
        
    write_excel_with_desc(
        df_mean, df_std, df_win, "11_k阶段定投累计价值与胜率矩阵.xlsx",
        {
            "模型说明": "模拟每年按 5% 递增金额进行定投（初始投入 1 份资金，第二期为 1.05 份，以此类推），测试 k={1,2...15} 个周期的表现。",
            "定投平均累计价值(总收入)": "在历史上任意一天开始执行该定投计划，到期后最终手里拿到的【总钱数（或总价值）】的均值。对应的本金大约为：1期=1, 5期=5.53, 10期=12.58, 15期=21.58。",
            "累计价值标准差(波动风险)": "反映拿到手的总收入在不同起始日下的波动程度。绝对数值越大说明金额不确定性越高。",
            "跑赢债券概率(%)": "核心胜率指标。无论本金多少，只要定投该资产最后到手的钱 > 一直定投中证全债到手的钱，即算作跑赢。这个胜率随着定投期数k的增加将显著提高。"
        }
    )
    
    print("\n✨ 46-60 号无方框乱码图表及 11 号终极报表已全部完美收割！")

if __name__ == "__main__":
    main()