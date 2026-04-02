import akshare as ak
import pandas as pd
import time

# 定义你需要拉取的指数名称和对应的代码
index_dict = {
    "SSE50": "sh000016",    # 上证50
    "CSI300": "sh000300",   # 沪深300
    "CSI1000": "sh000852"   # 中证1000
}

start_date = '2000-01-01'

print("开始批量拉取指数数据...")

for name, symbol in index_dict.items():
    print(f"正在获取 {name} ({symbol}) 的数据...")
    try:
        # 获取日频数据
        df = ak.stock_zh_index_daily(symbol=symbol)
        df['date'] = pd.to_datetime(df['date'])
        
        # 过滤日期并提取核心列
        df_filtered = df[(df['date'] >= start_date)][['date', 'close']]
        
        # 保存为独立的 CSV 文件
        filename = f"{name}_historical_data.csv"
        df_filtered.to_csv(filename, index=False)
        print(f"✅ {name} 数据已成功保存至 {filename}")
        
        # 稍微暂停一下，避免请求过快被接口限制
        time.sleep(1) 
        
    except Exception as e:
        print(f"❌ 获取 {name} 失败，错误信息: {e}")

print("全部任务完成！")