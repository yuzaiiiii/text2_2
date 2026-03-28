#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
销售分析系统主程序
"""

import pandas as pd
import matplotlib.pyplot as plt
import json
from openpyxl import Workbook
from sales_analysis import DataProcessor, Analyzer, Visualizer

# 示例数据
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

def main():
    """主程序入口"""
    print("=" * 60)
    print("销售分析系统 v1.0.0")
    print("=" * 60)
    
    # 1. 初始化模块
    data_processor = DataProcessor()
    analyzer = Analyzer()
    visualizer = Visualizer()
    
    # 2. 数据处理
    print("\n1. 数据处理阶段")
    print("-" * 40)
    
    df = data_processor.load_data(data_str)
    print("数据加载完成")
    
    validation_errors = data_processor.validate_data(df)
    if validation_errors:
        print("数据验证错误:")
        for error in validation_errors:
            print(f"  - {error}")
    else:
        print("数据验证通过")
    
    df = data_processor.clean_data(df)
    df = data_processor.preprocess_data(df)
    print("数据清洗和预处理完成")
    
    # 3. 数据分析
    print("\n2. 数据分析阶段")
    print("-" * 40)
    
    basic_stats = analyzer.basic_statistics(df)
    print("基础统计分析完成")
    
    category_stats = analyzer.category_analysis(df)
    print("类别分析完成")
    
    time_series_result = analyzer.time_series_analysis(df)
    print("时间序列分析完成")
    
    correlation = analyzer.correlation_analysis(df)
    print("相关性分析完成")
    
    rfm_result = analyzer.rfm_analysis(df)
    print("RFM分析完成")
    
    outliers = analyzer.anomaly_detection(df)
    print(f"异常检测完成，发现 {len(outliers)} 个异常值")
    
    # 4. 可视化
    print("\n3. 可视化阶段")
    print("-" * 40)
    
    fig1 = visualizer.plot_sales_trend(df)
    visualizer.save_figure(fig1, 'daily_sales_trend.png')
    
    fig2 = visualizer.plot_category_comparison(df)
    visualizer.save_figure(fig2, 'category_sales_profit.png')
    
    fig3 = visualizer.plot_correlation_heatmap(correlation)
    visualizer.save_figure(fig3, 'correlation_heatmap.png')
    
    fig4 = visualizer.plot_scatter(df, '销量', '销售额')
    visualizer.save_figure(fig4, 'sales_vs_volume_scatter.png')
    
    # 5. 数据导出
    print("\n4. 数据导出阶段")
    print("-" * 40)
    
    # 导出为JSON
    export_data = df.to_dict('records')
    with open('sales_data.json', 'w', encoding='utf-8') as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)
    print("数据已导出到: sales_data.json")
    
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
    print("数据已导出到: sales_data.xlsx")
    
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)
    
    plt.show()

if __name__ == "__main__":
    main()