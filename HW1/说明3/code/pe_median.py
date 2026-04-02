import akshare as ak
import pandas as pd
import matplotlib.pyplot as plt

# 1. 字体与环境设置 (适配中文)
plt.rcParams['font.family'] = ['SimHei', 'Arial Unicode MS', 'sans-serif'] 
plt.rcParams['axes.unicode_minus'] = False 

print("正在通过 AkShare 接口联网抓取上证指数真实历史估值数据，请稍候...")

try:
    # 2. 调用真实金融接口获取上证指数历史 PE-TTM (乐咕/理杏仁数据源)
    # 此接口返回真实的逐日历史估值数据
    df = ak.index_value_hist_funddb(symbol="上证指数", indicator="pe_ttm")
    
    # 数据清洗与日期转换
    df['日期'] = pd.to_datetime(df['日期'])
    
    # 筛选 2000 年至今的数据
    df = df[df['日期'].dt.year >= 2000]
    
    # 3. 绘制真实逐日走势图
    plt.figure(figsize=(14, 7))
    plt.plot(df['日期'], df['pe_ttm'], color='#1f77b4', linewidth=1.5, label="真实 PE-TTM")
    
    # 标记历史几次大底的估值极限
    plt.axhline(y=11, color='red', linestyle='--', alpha=0.7, label='11倍 (历史极度恐慌底)')
    plt.axhline(y=15, color='orange', linestyle='--', alpha=0.7, label='15倍 (合理估值中枢)')
    
    plt.title('2000-2025年上证指数真实市盈率（PE-TTM）逐日历史走势', fontsize=16, pad=15)
    plt.xlabel('日期', fontsize=12)
    plt.ylabel('市盈率 (PE-TTM)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(fontsize=11)
    
    # 将真实的底层数据保存为 CSV 供您在 Excel 中深入分析
    df.to_csv('Real_SSE_PE_History.csv', index=False, encoding='utf-8-sig')
    print("数据抓取成功！真实数据表已保存为 'Real_SSE_PE_History.csv'。")
    
    plt.tight_layout()
    plt.show()

except Exception as e:
    print(f"数据抓取失败，可能是由于网络原因或接口变更：{e}")
    print("建议：您可以登录同花顺 iFinD、Wind 或理杏仁官网直接导出绝对中位数数据。")