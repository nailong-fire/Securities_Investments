import pandas as pd
import numpy as np
import os

# =================================================================
# 1. 做法说明（Methodology - 官方终值匹配法）
# =================================================================
"""
逻辑说明：
- 我们已知官方在 06年底 和 25年底 的确切点位。
- 溢价倍数 (Dividend Premium) = (TR终/TR初) / (Price终/Price初)。
- 隐含日分红率 (daily_r) = 溢价倍数 ^ (1/总交易日数) - 1。
- TR点位 = Price_csv * (TR初/Price初) * (1 + daily_r)^t。
- 这样处理能确保你的定投终值与官方发布的“全收益”财富增长完全对齐。
"""

# 官方目标参数 (06年底收盘 vs 25年底收盘)
TARGETS = {
    "hs300": {
        "p_start": 2041.05, "p_end": 4629.94,
        "tr_start": 2079.90, "tr_end": 6826.62,
        "filename": "hs300_standard.csv"
    },
    "zz1000": {
        "p_start": 1485.10, "p_end": 7595.28,
        "tr_start": 1502.46, "tr_end": 8735.39,
        "filename": "zz1000_standard.csv"
    }
}

DIR = 'data/standardized'

def run_process():
    print(f"🚀 启动 ver0.3.2 精确对齐引擎...")
    print(f"📂 目标目录: {DIR}")

    for key, val in TARGETS.items():
        path = os.path.join(DIR, val['filename'])
        if not os.path.exists(path):
            print(f"❌ 错误：在 {DIR} 中找不到文件 {val['filename']}")
            continue

        # --- A. 计算官方溢价逻辑 ---
        # 价格指数在这 19 年涨了多少倍
        p_growth = val['p_end'] / val['p_start']
        # 全收益指数在这 19 年涨了多少倍
        tr_growth = val['tr_end'] / val['tr_start']
        # 全收益比价格指数多出来的“分红贡献倍数”
        total_premium = tr_growth / p_growth
        # 06年底时的 TR/Price 初始比例系数
        initial_ratio = val['tr_start'] / val['p_start']

        # --- B. 读取数据并求解隐含利率 ---
        df = pd.read_csv(path)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        
        N = len(df) # 实际交易日总数
        # 求解日分红率：使得 (1+r)^N 刚好等于总溢价倍数
        daily_r = np.power(total_premium, 1/N) - 1
        
        print(f"\n📊 正在重构 {key.upper()}:")
        print(f"   - 官方总分红溢价: {total_premium:.4f} 倍")
        print(f"   - 求解得到的日分红率: {daily_r:.10f}")

        # --- C. 执行连续乘法合成 ---
        # t 从 1 开始累加到 N
        t_sequence = np.arange(1, N + 1)
        # TR_t = 价格_t * 初始比例 * (1+r)^t
        df['close_tr'] = df['close'] * initial_ratio * np.power(1 + daily_r, t_sequence)

        # --- D. 覆盖并保存结果 ---
        # 1. 保存标准价格版
        price_out = os.path.join(DIR, f"{key}_price_std.csv")
        df[['date', 'close']].to_csv(price_out, index=False)
        
        # 2. 保存标准全收益版
        tr_out = os.path.join(DIR, f"{key}_tr_std.csv")
        df[['date', 'close_tr']].rename(columns={'close_tr': 'close'}).to_csv(tr_out, index=False)
        
        # 终值校验
        final_val = df['close_tr'].iloc[-1]
        print(f"   - 终值校验: 合成值 {final_val:.2f} | 官方目标 {val['tr_end']}")
        print(f"   - 匹配误差: {abs(final_val - val['tr_end'])/val['tr_end']:.6%}")

    # --- E. 处理债券与货币 (标准化命名) ---
    print("\n--- 正在标准化 债券/货币 文件名 ---")
    map_others = {
        'bond_h11001_standard.csv': 'bond_std.csv',
        'money_h11025_standard.csv': 'money_std.csv'
    }
    for old_name, new_name in map_others.items():
        old_path = os.path.join(DIR, old_name)
        if os.path.exists(old_path):
            df_o = pd.read_csv(old_path)
            df_o.to_csv(os.path.join(DIR, new_name), index=False)
            print(f"📁 已同步: {new_name}")

    print("\n" + "="*50)
    print("✨ data/standardized 文件夹已完成官方点位精确对齐！")
    print("📂 最终文件列表:", [f for f in os.listdir(DIR) if '_std.csv' in f])
    print("="*50)

if __name__ == "__main__":
    run_process()