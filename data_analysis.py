import pandas as pd
import matplotlib.pyplot as plt
import io
import numpy as np
from datetime import datetime, timedelta
from scipy import stats
import json
from openpyxl import Workbook
import time

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

# 性能计时装饰器
def timer(func):
    """函数执行时间计时装饰器"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"\n函数 {func.__name__} 执行时间: {end_time - start_time:.4f} 秒")
        return result
    return wrapper

# 1. 数据读取
data_str = """日期,产品类别,销售额,销量,成本,促销活动
2025-01-01,电子产品,12500,25,7500,无
2025-01-02,服装鞋帽,8300,41,4980,无
2025-01-03,食品饮料,5200,130,2600,无
2025-01-04,电子产品,15600,31,9400,无
2025-01-05,家居用品,7100,22,3550,无
2025-01-06,服装鞋帽,9400,47,5640,无
2025-01-07,食品饮料,6100,152,3050,无
2025-01-08,电子产品,14200,28,8500,无
2025-01-09,家居用品,8500,26,4250,无
2025-01-10,服装鞋帽,10200,51,6120,促销
2025-01-11,食品饮料,7800,195,3900,促销
2025-01-12,电子产品,16800,33,10100,无
2025-01-13,家居用品,9200,28,4600,无
2025-01-14,服装鞋帽,9800,49,5880,无
2025-01-15,食品饮料,6500,162,3250,无
2025-01-16,电子产品,17200,34,10300,促销
2025-01-17,家居用品,7800,24,3900,无
2025-01-18,服装鞋帽,11200,56,6720,促销
2025-01-19,食品饮料,8200,205,4100,促销
2025-01-20,电子产品,15800,31,9500,无
"""

# 数据验证函数
def validate_data(df):
    """
    验证数据的完整性和合理性
    
    参数:
        df (pd.DataFrame): 待验证的销售数据DataFrame
    
    返回:
        list: 错误信息列表，空列表表示验证通过
    
    验证项:
        1. 检查必填字段是否存在
        2. 检查数值字段是否为正值
        3. 检查成本是否大于销售额
        4. 检查日期格式是否正确
    """
    errors = []
    
    # 检查必填字段
    required_columns = ['日期', '产品类别', '销售额', '销量', '成本']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        errors.append(f"缺失必填字段: {missing_columns}")
    
    # 检查数值字段是否为正
    numeric_columns = ['销售额', '销量', '成本']
    for col in numeric_columns:
        if (df[col] <= 0).any():
            errors.append(f"{col} 包含非正值")
    
    # 检查成本是否大于销售额
    if (df['成本'] > df['销售额']).any():
        errors.append("存在成本大于销售额的记录")
    
    # 检查日期格式
    try:
        pd.to_datetime(df['日期'])
    except ValueError:
        errors.append("日期格式不正确")
    
    return errors

df = pd.read_csv(io.StringIO(data_str))
print("=" * 60)
print("1. 数据读取完成")
print("=" * 60)
print("数据前5行:")
print(df.head())
print()

# 数据验证
print("\n" + "=" * 60)
print("1.1 数据验证")
print("=" * 60)
validation_errors = validate_data(df)
if validation_errors:
    print("发现数据验证错误:")
    for error in validation_errors:
        print(f"  - {error}")
else:
    print("数据验证通过！")

# 2. 数据清洗
print("=" * 60)
print("2. 数据清洗")
print("=" * 60)

df = pd.read_csv(io.StringIO(data_str))

# 检查缺失值
missing_values = df.isnull().sum()
print("缺失值检查:")
print(missing_values)

# 转换日期格式
df['日期'] = pd.to_datetime(df['日期'])

# 计算利润和利润率
df['利润'] = df['销售额'] - df['成本']
df['利润率'] = (df['利润'] / df['销售额']) * 100

# 计算单位售价和单位成本
df['单位售价'] = df['销售额'] / df['销量']
df['单位成本'] = df['成本'] / df['销量']

# 计算每日增长率
df = df.sort_values('日期')
df['销售额增长率'] = df['销售额'].pct_change() * 100
df['利润增长率'] = df['利润'].pct_change() * 100

# 标记周末
df['是否周末'] = df['日期'].dt.dayofweek.isin([5, 6]).astype(int)

# 促销活动转换为数值
df['促销活动'] = df['促销活动'].map({'无': 0, '促销': 1})

print("\n清洗后的数据:")
print(df.round(2))
print()

# 检查数据类型
print("\n数据类型检查:")
print(df.dtypes)

# 3. 核心分析
print("=" * 60)
print("3. 核心统计分析")
print("=" * 60)

# 总体统计
print("\n总体统计信息:")
print(df[['销售额', '销量', '成本', '利润', '利润率']].describe().round(2))

# 按产品类别汇总
category_stats = df.groupby('产品类别').agg({
    '销售额': ['sum', 'mean', 'max', 'min', 'std'],
    '销量': ['sum', 'mean', 'max', 'min', 'std'],
    '利润': ['sum', 'mean', 'max', 'min', 'std'],
    '利润率': ['mean', 'max', 'min'],
    '单位售价': 'mean',
    '单位成本': 'mean'
}).round(2)

print("\n按产品类别汇总统计:")
print(category_stats)

# 按促销活动汇总
promotion_stats = df.groupby('促销活动').agg({
    '销售额': ['mean', 'sum'],
    '销量': ['mean', 'sum'],
    '利润': ['mean', 'sum'],
    '利润率': 'mean'
}).round(2)

print("\n按促销活动汇总统计:")
print(promotion_stats)

# 相关性分析
correlation = df[['销售额', '销量', '成本', '利润', '单位售价', '单位成本', '促销活动']].corr().round(2)
print("\n数值型变量相关性分析:")
print(correlation)

# 时间序列分析
print("\n" + "=" * 60)
print("4. 时间序列分析")
print("=" * 60)

# 每周统计
df['周'] = df['日期'].dt.isocalendar().week
weekly_stats = df.groupby('周').agg({
    '销售额': 'sum',
    '销量': 'sum',
    '利润': 'sum'
}).round(2)

print("\n每周销售统计:")
print(weekly_stats)

# 趋势分析
daily_sales = df.groupby('日期')['销售额'].sum()
print("\n每日销售额趋势:")
print(daily_sales.round(2))

# 预测分析（简单线性回归）
df['日期序号'] = (df['日期'] - df['日期'].min()).dt.days
X = df['日期序号'].values.reshape(-1, 1)
y = df['销售额'].values

slope, intercept, r_value, p_value, std_err = stats.linregress(X.flatten(), y)
print(f"\n销售额趋势预测:")
print(f"趋势线斜率: {slope:.2f}")
print(f"趋势线截距: {intercept:.2f}")
print(f"相关系数: {r_value:.2f}")
print(f"P值: {p_value:.4f}")
print(f"标准误差: {std_err:.2f}")

# 核心结论
print("\n" + "=" * 60)
print("5. 核心结论")
print("=" * 60)

total_sales = df['销售额'].sum()
total_profit = df['利润'].sum()
avg_profit_rate = df['利润率'].mean().round(2)
avg_daily_sales = df['销售额'].mean().round(2)

print(f"\n总销售额: {total_sales:,.2f} 元")
print(f"总利润: {total_profit:,.2f} 元")
print(f"平均利润率: {avg_profit_rate:.2f}%")
print(f"平均每日销售额: {avg_daily_sales:,.2f} 元")

# 找出表现最好的产品类别
best_category = df.groupby('产品类别')['利润'].sum().idxmax()
best_profit = df.groupby('产品类别')['利润'].sum().max()
print(f"\n利润最高的产品类别: {best_category} (总利润: {best_profit:,.2f} 元)")

# 找出销量最高的产品类别
best_sales_vol = df.groupby('产品类别')['销量'].sum().idxmax()
best_vol = df.groupby('产品类别')['销量'].sum().max()
print(f"销量最高的产品类别: {best_sales_vol} (总销量: {best_vol:,} 件)")

# 找出利润率最高的产品类别
best_profit_rate = df.groupby('产品类别')['利润率'].mean().idxmax()
best_rate = df.groupby('产品类别')['利润率'].mean().max().round(2)
print(f"利润率最高的产品类别: {best_profit_rate} (平均利润率: {best_rate:.2f}%)")

# 促销活动效果分析
promo_effect = promotion_stats.loc[1]['销售额']['mean'] / promotion_stats.loc[0]['销售额']['mean'] * 100
print(f"\n促销活动效果: 促销期间平均销售额比平时高 {promo_effect - 100:.2f}%")

# 趋势分析结论
if slope > 0:
    trend_direction = "上升"
elif slope < 0:
    trend_direction = "下降"
else:
    trend_direction = "平稳"

print(f"\n销售额整体趋势: {trend_direction} (斜率: {slope:.2f})")
print(f"趋势显著性: {'显著' if p_value < 0.05 else '不显著'} (P值: {p_value:.4f})")

# 可视化展示
print("\n" + "=" * 60)
print("6. 可视化展示")
print("=" * 60)

# 图表1: 各产品类别销售额和利润对比（柱状图）
fig1, ax1 = plt.subplots(figsize=(12, 6))
category_data = df.groupby('产品类别')[['销售额', '利润']].sum()

x = range(len(category_data))
width = 0.35

bars1 = ax1.bar([i - width/2 for i in x], category_data['销售额'], width, label='销售额', color='#4A90E2', alpha=0.8)
bars2 = ax1.bar([i + width/2 for i in x], category_data['利润'], width, label='利润', color='#50C878', alpha=0.8)

ax1.set_xlabel('产品类别', fontsize=12)
ax1.set_ylabel('金额 (元)', fontsize=12)
ax1.set_title('各产品类别销售额与利润对比', fontsize=14, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(category_data.index, fontsize=11)
ax1.legend(fontsize=11)
ax1.grid(axis='y', alpha=0.3)

# 添加数值标签
def add_labels(bars):
    for bar in bars:
        height = bar.get_height()
        ax1.annotate(f'{int(height):,}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10)

add_labels(bars1)
add_labels(bars2)

plt.tight_layout()
plt.savefig('category_sales_profit.png', dpi=300, bbox_inches='tight')
print("已保存图表: category_sales_profit.png")

# 图表2: 每日销售额趋势（折线图）
fig2, ax2 = plt.subplots(figsize=(12, 6))
daily_sales = df.groupby('日期')['销售额'].sum()

ax2.plot(daily_sales.index, daily_sales.values, marker='o', linewidth=2, markersize=8, color='#E74C3C')
ax2.fill_between(daily_sales.index, daily_sales.values, alpha=0.2, color='#E74C3C')

ax2.set_xlabel('日期', fontsize=12)
ax2.set_ylabel('销售额 (元)', fontsize=12)
ax2.set_title('每日销售额趋势图', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)

# 添加数值标签
for i, v in enumerate(daily_sales.values):
    ax2.annotate(f'{v:,}', 
                (daily_sales.index[i], v), 
                textcoords="offset points", 
                xytext=(0,10), 
                ha='center',
                fontsize=9)

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('daily_sales_trend.png', dpi=300, bbox_inches='tight')
print("已保存图表: daily_sales_trend.png")

# 图表3: 销量分布饼图
fig3, ax3 = plt.subplots(figsize=(10, 8))
category_vol = df.groupby('产品类别')['销量'].sum()

colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
wedges, texts, autotexts = ax3.pie(category_vol.values, 
                                   labels=category_vol.index, 
                                   autopct='%1.1f%%',
                                   colors=colors,
                                   startangle=90,
                                   textprops={'fontsize': 12})

ax3.set_title('各产品类别销量占比', fontsize=14, fontweight='bold')

# 美化百分比标签
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(11)

plt.tight_layout()
plt.savefig('sales_volume_pie.png', dpi=300, bbox_inches='tight')
print("已保存图表: sales_volume_pie.png")

# 图表4: 散点图 - 销售额 vs 销量
fig4, ax4 = plt.subplots(figsize=(12, 6))
scatter = ax4.scatter(df['销量'], df['销售额'], c=df['利润率'], cmap='viridis', s=100, alpha=0.7)

ax4.set_xlabel('销量', fontsize=12)
ax4.set_ylabel('销售额 (元)', fontsize=12)
ax4.set_title('销售额 vs 销量散点图', fontsize=14, fontweight='bold')
ax4.grid(True, alpha=0.3)

# 添加颜色条
plt.colorbar(scatter, label='利润率 (%)')

plt.tight_layout()
plt.savefig('sales_vs_volume_scatter.png', dpi=300, bbox_inches='tight')
print("已保存图表: sales_vs_volume_scatter.png")

# 图表5: 箱线图 - 产品类别销售额分布
fig5, ax5 = plt.subplots(figsize=(12, 6))
category_box = df.boxplot(column='销售额', by='产品类别', ax=ax5, patch_artist=True)

ax5.set_xlabel('产品类别', fontsize=12)
ax5.set_ylabel('销售额 (元)', fontsize=12)
ax5.set_title('各产品类别销售额分布箱线图', fontsize=14, fontweight='bold')
plt.suptitle('')  # 移除默认标题

plt.tight_layout()
plt.savefig('category_sales_boxplot.png', dpi=300, bbox_inches='tight')
print("已保存图表: category_sales_boxplot.png")

# 图表6: 热力图 - 相关性分析
fig6, ax6 = plt.subplots(figsize=(10, 8))
heatmap = ax6.imshow(correlation, cmap='coolwarm', interpolation='nearest')

# 设置刻度
ax6.set_xticks(np.arange(len(correlation.columns)))
ax6.set_yticks(np.arange(len(correlation.columns)))
ax6.set_xticklabels(correlation.columns, rotation=45, ha='right')
ax6.set_yticklabels(correlation.columns)

# 添加数值标签
for i in range(len(correlation.columns)):
    for j in range(len(correlation.columns)):
        ax6.text(j, i, correlation.iloc[i, j],
                 ha='center', va='center', color='white', fontweight='bold')

ax6.set_title('变量相关性热力图', fontsize=14, fontweight='bold')
plt.colorbar(heatmap)

plt.tight_layout()
plt.savefig('correlation_heatmap.png', dpi=300, bbox_inches='tight')
print("已保存图表: correlation_heatmap.png")

# 图表7: 促销活动对比图
fig7, ax7 = plt.subplots(figsize=(12, 6))
promo_comparison = promotion_stats['销售额']['mean'].values

ax7.bar(['无促销', '有促销'], promo_comparison, color=['#3498DB', '#E74C3C'], alpha=0.8)

ax7.set_xlabel('促销活动', fontsize=12)
ax7.set_ylabel('平均销售额 (元)', fontsize=12)
ax7.set_title('促销活动效果对比', fontsize=14, fontweight='bold')
ax7.grid(axis='y', alpha=0.3)

# 添加数值标签
for i, v in enumerate(promo_comparison):
    ax7.text(i, v + 100, f'{v:,.0f}', ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.savefig('promotion_comparison.png', dpi=300, bbox_inches='tight')
print("已保存图表: promotion_comparison.png")

# 图表8: 利润率趋势图
fig8, ax8 = plt.subplots(figsize=(12, 6))
ax8.plot(df['日期'], df['利润率'], marker='o', linewidth=2, markersize=8, color='#9B59B6')
ax8.fill_between(df['日期'], df['利润率'], alpha=0.2, color='#9B59B6')

ax8.set_xlabel('日期', fontsize=12)
ax8.set_ylabel('利润率 (%)', fontsize=12)
ax8.set_title('每日利润率趋势图', fontsize=14, fontweight='bold')
ax8.grid(True, alpha=0.3)

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('profit_rate_trend.png', dpi=300, bbox_inches='tight')
print("已保存图表: profit_rate_trend.png")

# 图表9: 星期几销售对比
fig9, ax9 = plt.subplots(figsize=(12, 6))
weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
weekday_labels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

# 先计算星期几销售数据
df['星期'] = df['日期'].dt.day_name()
weekday_sales = df.groupby('星期')['销售额'].sum().reindex(weekday_order)
weekday_values = weekday_sales.values

ax9.bar(weekday_labels, weekday_values, color='#1ABC9C', alpha=0.8)

ax9.set_xlabel('星期', fontsize=12)
ax9.set_ylabel('销售额 (元)', fontsize=12)
ax9.set_title('星期几销售对比', fontsize=14, fontweight='bold')
ax9.grid(axis='y', alpha=0.3)

# 添加数值标签
for i, v in enumerate(weekday_values):
    ax9.text(i, v + 500, f'{v:,.0f}', ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.savefig('weekday_sales.png', dpi=300, bbox_inches='tight')
print("已保存图表: weekday_sales.png")

print("\n所有图表已生成并保存！")

# 数据导出功能
print("\n" + "=" * 60)
print("7. 数据导出")
print("=" * 60)

# 导出为JSON
export_data = df.to_dict('records')
with open('sales_data.json', 'w', encoding='utf-8') as f:
    json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
print("已导出数据到: sales_data.json")

# 导出为Excel
wb = Workbook()
ws = wb.active
ws.title = "销售数据"

# 写入表头
for col, header in enumerate(df.columns, 1):
    ws.cell(row=1, column=col, value=header)

# 写入数据
for row, data in enumerate(df.values, 2):
    for col, value in enumerate(data, 1):
        ws.cell(row=row, column=col, value=value)

wb.save('sales_data.xlsx')
print("已导出数据到: sales_data.xlsx")

# 异常检测
print("\n" + "=" * 60)
print("8. 异常检测")
print("=" * 60)

# 使用Z-score检测异常值
z_scores = np.abs(stats.zscore(df[['销售额', '销量', '利润']]))
threshold = 3
outliers = (z_scores > threshold).any(axis=1)

print(f"检测到异常值数量: {outliers.sum()}")
if outliers.sum() > 0:
    print("\n异常值记录:")
    print(df[outliers])

# 9. 高级分析：RFM模型
print("\n" + "=" * 60)
print("9. RFM客户价值分析")
print("=" * 60)

# 假设每个记录代表一个客户订单
# 计算RFM指标
current_date = df['日期'].max() + timedelta(days=1)

# 使用多层索引正确计算RFM三个指标
rfm = df.groupby('产品类别').agg({
    '日期': lambda x: (current_date - x.max()).days,  # Recency
    '销售额': ['count', 'sum']  # Frequency, Monetary
})
# 重命名列
rfm.columns = ['R', 'F', 'M']

# RFM评分
rfm['R_score'] = pd.qcut(rfm['R'], 4, labels=[4, 3, 2, 1])
rfm['F_score'] = pd.qcut(rfm['F'].rank(method='first'), 4, labels=[1, 2, 3, 4])
rfm['M_score'] = pd.qcut(rfm['M'], 4, labels=[1, 2, 3, 4])

# 计算RFM总分
rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)

print("\nRFM分析结果:")
print(rfm.round(2))

# 10. 季节性分析
print("\n" + "=" * 60)
print("10. 季节性分析")
print("=" * 60)

# 分析星期几销售情况（已在图表9中计算，直接使用）
weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

print("\n按星期几销售情况:")
print(weekday_sales.round(2))

# 11. 产品组合分析
print("\n" + "=" * 60)
print("11. 产品组合分析")
print("=" * 60)

# 计算产品类别销售额和销量的相关性
# 先按产品类别计算平均销售额和平均销量，然后计算相关性
category_summary = df.groupby('产品类别')[['销售额', '销量']].mean()
category_correlation = category_summary.corr()
print("\n产品类别相关性:")
print(category_correlation.round(2))

print("\n" + "=" * 60)
print("分析完成！")
print("=" * 60)

plt.show()
