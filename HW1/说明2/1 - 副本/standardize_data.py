import pandas as pd
import os
import glob

START_DATE = '2007-01-01'
END_DATE = '2025-12-31'
INPUT_DIR = os.path.join('data', 'raw')
OUTPUT_DIR = os.path.join('data', 'standardized')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 搜索关键词映射
SEARCH_KEYWORDS = {
    "hs300_standard.csv": "300",
    "zz1000_standard.csv": "1000",
    "bond_h11001_standard.csv": "11001",
    "money_h11025_standard.csv": "11025"
}

def standardize():
    print(f"🚀 启动‘暴力嗅探’模式...")
    print(f"📂 扫描目录: {os.path.abspath(INPUT_DIR)}")
    
    # 获取目录下所有文件
    all_files = os.listdir(INPUT_DIR)
    print(f"检测到文件: {all_files}\n")

    for target, keyword in SEARCH_KEYWORDS.items():
        # 在文件名列表中寻找包含关键词的文件
        found_file = None
        for f in all_files:
            if keyword in f:
                found_file = f
                break
        
        if not found_file:
            print(f"⚠️ 还是没找到包含 '{keyword}' 的文件，请手动确认该文件是否在 data/raw 目录下。")
            continue
            
        source_path = os.path.join(INPUT_DIR, found_file)
                
        try:
            # 兼容读取 CSV 和 Excel
            if found_file.lower().endswith('.csv'):
                df = pd.read_csv(source_path)
            else:
                df = pd.read_excel(source_path)

            date_col = [c for c in df.columns if '日期' in str(c) or 'date' in str(c).lower()][0]
            val_col = [c for c in df.columns if c != date_col and any(x in str(c) for x in ['Close', '收盘', '300', '1000', '值'])][0]
            
            if df[date_col].dtype != 'object' and not pd.api.types.is_datetime64_any_dtype(df[date_col]):
                df[date_col] = pd.to_datetime(df[date_col].astype(str), format='%Y%m%d', errors='coerce')
            else:
                df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            
            new_df = df[[date_col, val_col]].copy()
            new_df.columns = ['date', 'close']
            new_df = new_df.dropna().sort_values('date').drop_duplicates('date')
            new_df.set_index('date', inplace=True)
            
            final_df = new_df.loc[START_DATE:END_DATE]
            
            final_df.to_csv(os.path.join(OUTPUT_DIR, target), encoding='utf-8-sig')
            print(f"   ✅ 成功！样本数: {len(final_df)}")
            
        except Exception as e:
            print(f"   ❌ 出错: {e}")

    print(f"\n✨ 整理任务完成！")

if __name__ == "__main__":
    standardize()
