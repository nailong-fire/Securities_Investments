# 首先需要在终端安装 akshare 和 pandas: 
# pip install akshare pandas

import akshare as ak
import pandas as pd

print("正在调用接口拉取上证指数数据，请稍候...")
# 获取上证指数历史日频数据
df = ak.stock_zh_index_daily(symbol="sh000001")

# 将日期列转换为 datetime 格式以便过滤
df['date'] = pd.to_datetime(df['date'])

# 过滤出 2000-01-01 至今的数据
df_filtered = df[(df['date'] >= '2000-01-01')]

# 提取我们需要的核心列：日期和收盘价
df_final = df_filtered[['date', 'close']]

# 保存到本地
df_final.to_csv("sh000001_2000_2025.csv", index=False)
print("搞定！数据已保存为 sh000001_2000_2025.csv")