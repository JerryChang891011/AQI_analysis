import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json

# 1. 檔案讀取與前處理
def load_and_clean_data():
    with open('AQI.json', 'r', encoding='utf-8-sig') as f:
        df_aqi = pd.DataFrame(json.load(f))
    df_aqi = df_aqi[['item1', 'item2', 'value8']]
    df_aqi.columns = ['日期', '縣市', 'AQI不良率']
    df_aqi = df_aqi[df_aqi['日期'].str.contains('月')].copy()
    df_aqi['縣市'] = df_aqi['縣市'].str.replace('台', '臺')
    df_aqi['AQI不良率'] = pd.to_numeric(df_aqi['AQI不良率'], errors='coerce')

    df_car = pd.read_csv('六都車輛登記.csv', encoding='utf-8-sig')
    df_car = df_car.dropna(axis=1, how='all')
    df_car_melted = df_car.melt(id_vars=['統計期'], var_name='縣市', value_name='車輛數')
    df_car_melted['縣市'] = df_car_melted['縣市'].str.replace('台', '臺')
    df_car_melted['車輛數'] = df_car_melted['車輛數'].astype(str).str.replace(',', '').astype(int)
    df_car_melted['車輛數_萬'] = df_car_melted['車輛數'] / 10000
    df_car_melted['日期'] = df_car_melted['統計期'].str.replace('底', '').str.strip()
    
    df = pd.merge(df_aqi, df_car_melted, on=['日期', '縣市'], how='inner')

    # ==================== ### 修改處 (開始) ====================
    # 1. 使用正規表示式 (Regex) 提取「年」和「月」的數字
    # 2. 轉換成 int 整數型態 (讓電腦知道 10 > 2)
    df['sort_year'] = df['日期'].str.extract(r'(\d+)年').astype(int)
    df['sort_month'] = df['日期'].str.extract(r'(\d+)月').astype(int)

    # 3. 依照 縣市 -> 年 -> 月 進行正確的邏輯排序
    df = df.sort_values(['縣市', 'sort_year', 'sort_month'])
    # ==================== ### 修改處 (結束) ====================
    
    return df

df_final = load_and_clean_data()

# 設定全域字體
plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei'] 
plt.rcParams['axes.unicode_minus'] = False
sns.set_theme(style="white", font='Microsoft JhengHei')

# ==========================================
# 圖表一：六都趨勢對照圖 (位置上移優化)
# ==========================================  
cities = df_final['縣市'].unique()
fig1, axes = plt.subplots(3, 2, figsize=(20, 18))

# 透過 top 參數將整組圖表往上移 (0.95 -> 0.98)
# 微調 hspace (0.8 -> 0.7) 讓上下分布更均勻
plt.subplots_adjust(top=0.95, bottom=0.12, left=0.05, right=0.95, hspace=0.8, wspace=0.3) 
axes = axes.flatten()

for i, city in enumerate(cities):
    city_data = df_final[df_final['縣市'] == city]
    ax1 = axes[i]
    
    # AQI 不良率 (長條圖)
    ax1.bar(city_data['日期'], city_data['AQI不良率'], color='salmon', alpha=0.4, label='AQI不良率 (%)')
    ax1.set_ylabel('AQI > 100 比率 (%)', color='red', fontsize=10, labelpad=12)
    ax1.set_title(f'【{city}】趨勢分析', fontsize=14, fontweight='bold', pad=15)
    ax1.tick_params(axis='y', labelcolor='red')
    
    # 車輛數 (折線圖 - 雙軸)
    ax2 = ax1.twinx()
    ax2.plot(city_data['日期'], city_data['車輛數_萬'], color='royalblue', marker='o', linewidth=2, label='車輛數(萬)')
    ax2.set_ylabel('車輛登記 (萬輛)', color='blue', fontsize=10, labelpad=12)
    ax2.tick_params(axis='y', labelcolor='blue')
    
    # 圖例
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc='upper left', fontsize=10, frameon=True)
    
    # X 軸標籤
    ax1.set_xticks(range(len(city_data['日期'])))
    ax1.set_xticklabels(city_data['日期'], rotation=45, ha='right', fontsize=9)
    ax1.yaxis.grid(True, linestyle=':', alpha=0.6)

# ==========================================
# 圖表二：各縣市月份 AQI 熱力圖
# ==========================================
plt.figure(figsize=(12, 9))
aqi_pivot = df_final.pivot(index='日期', columns='縣市', values='AQI不良率')
sns.heatmap(aqi_pivot, annot=True, cmap='YlOrRd', fmt=".1f", linewidths=.5, cbar_kws={'label': 'AQI > 100 比率 (%)'})
plt.title('六都月份空氣不良率熱力圖分析', fontsize=16, fontweight='bold', pad=25)
plt.xlabel('縣市', fontsize=12, labelpad=10)
plt.ylabel('統計月份', fontsize=12, labelpad=10)
plt.xticks(rotation=0)

plt.tight_layout()
plt.show()