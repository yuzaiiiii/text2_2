import pandas as pd
import matplotlib.pyplot as plt
import io
import numpy as np
from datetime import datetime, timedelta
from scipy import stats
import json
from openpyxl import Workbook
import time

# 设置中文显示 - 添加更多字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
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
    """验证数据的完整性和合理性
    
    参数:
        df: 待验证的DataFrame
    
    返回:
        list: 错误信息列表，为空表示验证通过
    """
    errors = []
    
    # 检查DataFrame是否为空
    if df is None or df.empty:
        errors.append("数据为空")
        return errors
    
    # 检查必填字段
    required_columns = ['日期', '产品类别', '销售额', '销量', '成本']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        errors.append(f"缺失必填字段: {missing_columns}")
    
    # 检查数值字段是否为正
    numeric_columns = ['销售额', '销量', '成本']
    for col in numeric_columns:
        if col in df.columns:
            # 检查是否为数值类型
            if not pd.api.types.is_numeric_dtype(df[col]):
                errors.append(f"{col} 不是数值类型")
            # 检查是否有缺失值
            if df[col].isnull().any():
                errors.append(f"{col} 包含缺失值")
            # 检查是否为正值
            if (df[col] <= 0).any():
                errors.append(f"{col} 包含非正值")
    
    # 检查成本是否大于销售额
    if '成本' in df.columns and '销售额' in df.columns:
        if (df['成本'] > df['销售额']).any():
            errors.append("存在成本大于销售额的记录")
    
    # 检查日期格式
    if '日期' in df.columns:
        try:
            pd.to_datetime(df['日期'])
        except ValueError:
            errors.append("日期格式不正确")
        except Exception as e:
            errors.append(f"日期验证失败: {str(e)}")
    
    return errors

# 数据读取
try:
    df = pd.read_csv(io.StringIO(data_str))
    print("=" * 60)
    print("1. 数据读取完成")
    print("=" * 60)
    print("数据前5行:")
    print(df.head())
    print()
except Exception as e:
    print(f"数据读取失败: {str(e)}")
    exit(1)

# 数据验证
print("\n" + "=" * 60)
print("1.1 数据验证")
print("=" * 60)
try:
    validation_errors = validate_data(df)
    if validation_errors:
        print("发现数据验证错误:")
        for error in validation_errors:
            print(f"  - {error}")
        # 询问用户是否继续
        print("\n警告: 存在数据验证错误，继续分析可能导致结果不准确")
    else:
        print("数据验证通过！")
except Exception as e:
    print(f"数据验证过程中发生错误: {str(e)}")
    exit(1)

# 2. 数据清洗
print("=" * 60)
print("2. 数据清洗")
print("=" * 60)

try:
    # 重新读取数据进行清洗
    df = pd.read_csv(io.StringIO(data_str))
except Exception as e:
    print(f"数据读取失败: {str(e)}")
    exit(1)

# 检查缺失值
try:
    missing_values = df.isnull().sum()
    print("缺失值检查:")
    print(missing_values)
    
    # 如果有缺失值，进行处理
    if missing_values.sum() > 0:
        print("\n发现缺失值，将进行填充处理...")
        # 数值列用均值填充
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].mean(), inplace=True)
                print(f"  - {col}: 已用均值填充")
except Exception as e:
    print(f"缺失值检查失败: {str(e)}")

# 转换日期格式
try:
    df['日期'] = pd.to_datetime(df['日期'])
    print("\n日期格式转换成功")
except Exception as e:
    print(f"日期格式转换失败: {str(e)}")
    print("尝试使用错误容忍模式...")
    df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
    # 检查是否有转换失败的日期
    if df['日期'].isnull().any():
        print(f"警告: 有 {df['日期'].isnull().sum()} 条记录的日期转换失败，已标记为NaT")

# 计算利润和利润率 - 添加除零保护
try:
    if '销售额' in df.columns and '成本' in df.columns:
        df['利润'] = df['销售额'] - df['成本']
        # 计算利润率，添加除零保护
        df['利润率'] = df.apply(lambda row: (row['利润'] / row['销售额']) * 100 if row['销售额'] > 0 else 0, axis=1)
        print("\n利润和利润率计算完成")
except Exception as e:
    print(f"利润和利润率计算失败: {str(e)}")

# 计算单位售价和单位成本 - 添加除零保护
try:
    if '销售额' in df.columns and '销量' in df.columns and '成本' in df.columns:
        df['单位售价'] = df.apply(lambda row: row['销售额'] / row['销量'] if row['销量'] > 0 else 0, axis=1)
        df['单位成本'] = df.apply(lambda row: row['成本'] / row['销量'] if row['销量'] > 0 else 0, axis=1)
        print("单位售价和单位成本计算完成")
except Exception as e:
    print(f"单位售价和单位成本计算失败: {str(e)}")

# 计算每日增长率
try:
    df = df.sort_values('日期')
    if '销售额' in df.columns:
        df['销售额增长率'] = df['销售额'].pct_change() * 100
        # 填充第一个值的NaN为0
        df['销售额增长率'].fillna(0, inplace=True)
    if '利润' in df.columns:
        df['利润增长率'] = df['利润'].pct_change() * 100
        # 填充第一个值的NaN为0
        df['利润增长率'].fillna(0, inplace=True)
    print("每日增长率计算完成")
except Exception as e:
    print(f"每日增长率计算失败: {str(e)}")

# 标记周末
try:
    df['是否周末'] = df['日期'].dt.dayofweek.isin([5, 6]).astype(int)
    print("周末标记完成")
except Exception as e:
    print(f"周末标记失败: {str(e)}")

# 促销活动转换为数值
try:
    if '促销活动' in df.columns:
        # 先检查有哪些唯一值
        unique_values = df['促销活动'].unique()
        print(f"\n促销活动原始值: {unique_values}")
        # 转换为数值
        df['促销活动'] = df['促销活动'].map({'无': 0, '促销': 1})
        # 填充可能的NaN值为0
        df['促销活动'].fillna(0, inplace=True)
        print("促销活动转换为数值完成")
except Exception as e:
    print(f"促销活动转换失败: {str(e)}")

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
try:
    print("\n总体统计信息:")
    # 只选择存在的列
    available_cols = [col for col in ['销售额', '销量', '成本', '利润', '利润率'] if col in df.columns]
    if available_cols:
        print(df[available_cols].describe().round(2))
    else:
        print("没有可用于统计分析的列")
except Exception as e:
    print(f"总体统计分析失败: {str(e)}")

# 按产品类别汇总
try:
    # 动态构建聚合字典，只包含存在的列
    agg_dict = {}
    if '销售额' in df.columns:
        agg_dict['销售额'] = ['sum', 'mean', 'max', 'min', 'std']
    if '销量' in df.columns:
        agg_dict['销量'] = ['sum', 'mean', 'max', 'min', 'std']
    if '利润' in df.columns:
        agg_dict['利润'] = ['sum', 'mean', 'max', 'min', 'std']
    if '利润率' in df.columns:
        agg_dict['利润率'] = ['mean', 'max', 'min']
    if '单位售价' in df.columns:
        agg_dict['单位售价'] = 'mean'
    if '单位成本' in df.columns:
        agg_dict['单位成本'] = 'mean'
    
    if '产品类别' in df.columns and agg_dict:
        category_stats = df.groupby('产品类别').agg(agg_dict).round(2)
        print("\n按产品类别汇总统计:")
        print(category_stats)
    else:
        print("\n无法进行产品类别汇总统计：缺少必要的列")
except Exception as e:
    print(f"按产品类别汇总统计失败: {str(e)}")

# 按促销活动汇总
try:
    # 动态构建聚合字典
    agg_dict_promo = {}
    if '销售额' in df.columns:
        agg_dict_promo['销售额'] = ['mean', 'sum']
    if '销量' in df.columns:
        agg_dict_promo['销量'] = ['mean', 'sum']
    if '利润' in df.columns:
        agg_dict_promo['利润'] = ['mean', 'sum']
    if '利润率' in df.columns:
        agg_dict_promo['利润率'] = 'mean'
    
    if '促销活动' in df.columns and agg_dict_promo:
        promotion_stats = df.groupby('促销活动').agg(agg_dict_promo).round(2)
        print("\n按促销活动汇总统计:")
        print(promotion_stats)
    else:
        print("\n无法进行促销活动汇总统计：缺少必要的列")
except Exception as e:
    print(f"按促销活动汇总统计失败: {str(e)}")

# 相关性分析
try:
    # 只选择存在的数值列
    corr_cols = [col for col in ['销售额', '销量', '成本', '利润', '单位售价', '单位成本', '促销活动'] if col in df.columns]
    if len(corr_cols) >= 2:
        correlation = df[corr_cols].corr().round(2)
        print("\n数值型变量相关性分析:")
        print(correlation)
    else:
        print("\n无法进行相关性分析：需要至少2个数值列")
except Exception as e:
    print(f"相关性分析失败: {str(e)}")

# 时间序列分析
print("\n" + "=" * 60)
print("4. 时间序列分析")
print("=" * 60)

# 每周统计
try:
    if '日期' in df.columns:
        df['周'] = df['日期'].dt.isocalendar().week
        # 动态构建聚合字典
        weekly_agg = {}
        if '销售额' in df.columns:
            weekly_agg['销售额'] = 'sum'
        if '销量' in df.columns:
            weekly_agg['销量'] = 'sum'
        if '利润' in df.columns:
            weekly_agg['利润'] = 'sum'
        
        if weekly_agg:
            weekly_stats = df.groupby('周').agg(weekly_agg).round(2)
            print("\n每周销售统计:")
            print(weekly_stats)
        else:
            print("\n无法进行每周统计：缺少必要的列")
except Exception as e:
    print(f"每周统计失败: {str(e)}")

# 趋势分析
try:
    if '日期' in df.columns and '销售额' in df.columns:
        daily_sales = df.groupby('日期')['销售额'].sum()
        print("\n每日销售额趋势:")
        print(daily_sales.round(2))
    else:
        print("\n无法进行趋势分析：缺少日期或销售额列")
except Exception as e:
    print(f"趋势分析失败: {str(e)}")

# 预测分析（简单线性回归）
try:
    if '日期' in df.columns and '销售额' in df.columns:
        df['日期序号'] = (df['日期'] - df['日期'].min()).dt.days
        X = df['日期序号'].values.reshape(-1, 1)
        y = df['销售额'].values
        
        # 检查是否有足够的数据点
        if len(X) >= 2:
            slope, intercept, r_value, p_value, std_err = stats.linregress(X.flatten(), y)
            print(f"\n销售额趋势预测:")
            print(f"趋势线斜率: {slope:.2f}")
            print(f"趋势线截距: {intercept:.2f}")
            print(f"相关系数: {r_value:.2f}")
            print(f"P值: {p_value:.4f}")
            print(f"标准误差: {std_err:.2f}")
        else:
            print("\n无法进行趋势预测：数据点不足")
    else:
        print("\n无法进行趋势预测：缺少日期或销售额列")
except Exception as e:
    print(f"趋势预测失败: {str(e)}")

# 核心结论
print("\n" + "=" * 60)
print("5. 核心结论")
print("=" * 60)

try:
    if '销售额' in df.columns:
        total_sales = df['销售额'].sum()
        avg_daily_sales = df['销售额'].mean().round(2)
        print(f"\n总销售额: {total_sales:,.2f} 元")
        print(f"平均每日销售额: {avg_daily_sales:,.2f} 元")
    
    if '利润' in df.columns:
        total_profit = df['利润'].sum()
        print(f"总利润: {total_profit:,.2f} 元")
    
    if '利润率' in df.columns:
        avg_profit_rate = df['利润率'].mean().round(2)
        print(f"平均利润率: {avg_profit_rate:.2f}%")
except Exception as e:
    print(f"核心结论计算失败: {str(e)}")

# 找出表现最好的产品类别
try:
    if '产品类别' in df.columns:
        if '利润' in df.columns:
            profit_by_category = df.groupby('产品类别')['利润'].sum()
            if not profit_by_category.empty:
                best_category = profit_by_category.idxmax()
                best_profit = profit_by_category.max()
                print(f"\n利润最高的产品类别: {best_category} (总利润: {best_profit:,.2f} 元)")
        
        if '销量' in df.columns:
            volume_by_category = df.groupby('产品类别')['销量'].sum()
            if not volume_by_category.empty:
                best_sales_vol = volume_by_category.idxmax()
                best_vol = volume_by_category.max()
                print(f"销量最高的产品类别: {best_sales_vol} (总销量: {best_vol:,} 件)")
        
        if '利润率' in df.columns:
            rate_by_category = df.groupby('产品类别')['利润率'].mean()
            if not rate_by_category.empty:
                best_profit_rate = rate_by_category.idxmax()
                best_rate = rate_by_category.max().round(2)
                print(f"利润率最高的产品类别: {best_profit_rate} (平均利润率: {best_rate:.2f}%)")
except Exception as e:
    print(f"产品类别分析失败: {str(e)}")

# 促销活动效果分析 - 添加除零保护
try:
    if '促销活动' in df.columns and '销售额' in df.columns:
        # 重新计算促销活动统计（避免依赖之前的变量）
        promo_mean = df.groupby('促销活动')['销售额'].mean()
        if 0 in promo_mean.index and 1 in promo_mean.index:
            if promo_mean[0] > 0:
                promo_effect = promo_mean[1] / promo_mean[0] * 100
                print(f"\n促销活动效果: 促销期间平均销售额比平时高 {promo_effect - 100:.2f}%")
            else:
                print(f"\n促销活动效果: 无法计算（平时销售额为0）")
        else:
            print("\n促销活动效果: 数据不足（需要同时有促销和无促销的数据）")
except Exception as e:
    print(f"促销活动效果分析失败: {str(e)}")

# 趋势分析结论
try:
    # 检查斜率和p值是否已定义
    if 'slope' in locals() and 'p_value' in locals():
        if slope > 0:
            trend_direction = "上升"
        elif slope < 0:
            trend_direction = "下降"
        else:
            trend_direction = "平稳"
        
        print(f"\n销售额整体趋势: {trend_direction} (斜率: {slope:.2f})")
        print(f"趋势显著性: {'显著' if p_value < 0.05 else '不显著'} (P值: {p_value:.4f})")
    else:
        print("\n无法进行趋势分析：趋势预测未成功执行")
except Exception as e:
    print(f"趋势分析结论失败: {str(e)}")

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

# 添加数值标签 - 格式化显示
for i in range(len(correlation.columns)):
    for j in range(len(correlation.columns)):
        ax6.text(j, i, f'{correlation.iloc[i, j]:.2f}',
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
# 先计算weekday_sales再使用
weekday_sales_temp = df.groupby('星期')['销售额'].sum().reindex(weekday_order)
# 填充NaN值为0
weekday_sales_temp = weekday_sales_temp.fillna(0)
weekday_values = weekday_sales_temp.values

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
try:
    export_data = df.to_dict('records')
    with open('sales_data.json', 'w', encoding='utf-8') as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
    print("已导出数据到: sales_data.json")
except Exception as e:
    print(f"导出JSON失败: {str(e)}")

# 导出为Excel
try:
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
except Exception as e:
    print(f"导出Excel失败: {str(e)}")

# 异常检测
print("\n" + "=" * 60)
print("8. 异常检测")
print("=" * 60)

# 使用Z-score检测异常值
try:
    # 只选择存在的数值列
    zscore_cols = [col for col in ['销售额', '销量', '利润'] if col in df.columns]
    if zscore_cols:
        z_scores = np.abs(stats.zscore(df[zscore_cols]))
        threshold = 3
        outliers = (z_scores > threshold).any(axis=1)
        
        print(f"检测到异常值数量: {outliers.sum()}")
        if outliers.sum() > 0:
            print("\n异常值记录:")
            print(df[outliers])
    else:
        print("无法进行异常检测：缺少必要的数值列")
except Exception as e:
    print(f"异常检测失败: {str(e)}")

# 9. 高级分析：RFM模型
print("\n" + "=" * 60)
print("9. RFM客户价值分析")
print("=" * 60)

# 假设每个记录代表一个客户订单
try:
    if '日期' in df.columns and '产品类别' in df.columns and '销售额' in df.columns:
        # 计算RFM指标 - 修复键重复问题
        current_date = df['日期'].max() + timedelta(days=1)
        
        rfm = df.groupby('产品类别').agg(
            R=('日期', lambda x: (current_date - x.max()).days),
            F=('销售额', 'count'),
            M=('销售额', 'sum')
        )
        
        # RFM评分 - 添加异常处理
        try:
            rfm['R_score'] = pd.qcut(rfm['R'], 4, labels=[4, 3, 2, 1])
        except Exception:
            # 如果分箱失败，使用等频分箱或简单排序
            rfm['R_score'] = pd.cut(rfm['R'], 4, labels=[4, 3, 2, 1])
        
        try:
            rfm['F_score'] = pd.qcut(rfm['F'].rank(method='first'), 4, labels=[1, 2, 3, 4])
        except Exception:
            rfm['F_score'] = pd.cut(rfm['F'].rank(method='first'), 4, labels=[1, 2, 3, 4])
        
        try:
            rfm['M_score'] = pd.qcut(rfm['M'], 4, labels=[1, 2, 3, 4])
        except Exception:
            rfm['M_score'] = pd.cut(rfm['M'], 4, labels=[1, 2, 3, 4])
        
        # 计算RFM总分
        rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)
        
        print("\nRFM分析结果:")
        print(rfm.round(2))
    else:
        print("无法进行RFM分析：缺少必要的列")
except Exception as e:
    print(f"RFM分析失败: {str(e)}")

# 10. 季节性分析
print("\n" + "=" * 60)
print("10. 季节性分析")
print("=" * 60)

# 分析星期几销售情况
try:
    if '日期' in df.columns and '销售额' in df.columns:
        df['星期'] = df['日期'].dt.day_name()
        weekday_sales = df.groupby('星期')['销售额'].sum().reindex(
            ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        )
        # 填充NaN值为0
        weekday_sales = weekday_sales.fillna(0)
        
        print("\n按星期几销售情况:")
        print(weekday_sales.round(2))
    else:
        print("无法进行季节性分析：缺少日期或销售额列")
except Exception as e:
    print(f"季节性分析失败: {str(e)}")

# 11. 产品组合分析
print("\n" + "=" * 60)
print("11. 产品组合分析")
print("=" * 60)

# 计算交叉销售机会 - 修复相关性计算
try:
    if '销售额' in df.columns and '销量' in df.columns:
        category_correlation = df[['销售额', '销量']].corr().iloc[0, 1]
        print(f"\n销售额与销量相关性: {category_correlation:.2f}")
    else:
        print("无法进行产品组合分析：缺少销售额或销量列")
except Exception as e:
    print(f"产品组合分析失败: {str(e)}")

print("\n" + "=" * 60)
print("分析完成！")
print("=" * 60)

plt.show()
