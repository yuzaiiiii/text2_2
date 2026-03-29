#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据可视化实现类
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from .visualization_interface import VisualizationInterface

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class Visualizer(VisualizationInterface):
    """数据可视化实现"""
    
    def plot_sales_trend(self, df: pd.DataFrame) -> plt.Figure:
        """绘制销售趋势图"""
        try:
            # 检查DataFrame是否为空
            if df.empty or '日期' not in df.columns or '销售额' not in df.columns:
                fig, ax = plt.subplots(figsize=(12, 6))
                ax.text(0.5, 0.5, '数据不足，无法绘制图表', 
                       ha='center', va='center', fontsize=14)
                return fig
            
            fig, ax = plt.subplots(figsize=(12, 6))
            daily_sales = df.groupby('日期')['销售额'].sum()
            
            ax.plot(daily_sales.index, daily_sales.values, marker='o', linewidth=2, markersize=8, color='#E74C3C')
            ax.fill_between(daily_sales.index, daily_sales.values, alpha=0.2, color='#E74C3C')
            
            ax.set_xlabel('日期', fontsize=12)
            ax.set_ylabel('销售额 (元)', fontsize=12)
            ax.set_title('每日销售额趋势图', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            # 添加数值标签
            for i, v in enumerate(daily_sales.values):
                ax.annotate(f'{v:,}', 
                           (daily_sales.index[i], v), 
                           textcoords="offset points", 
                           xytext=(0,10), 
                           ha='center',
                           fontsize=9)
            
            plt.xticks(rotation=45)
            plt.tight_layout()
            return fig
        except Exception as e:
            print(f"绘制销售趋势图失败: {str(e)}")
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(0.5, 0.5, f'绘图失败: {str(e)}', 
                       ha='center', va='center', fontsize=12)
            return fig
    
    def plot_category_comparison(self, df: pd.DataFrame) -> plt.Figure:
        """绘制类别对比图"""
        try:
            # 检查DataFrame是否为空
            if df.empty or '产品类别' not in df.columns:
                fig, ax = plt.subplots(figsize=(12, 6))
                ax.text(0.5, 0.5, '数据不足，无法绘制图表', 
                       ha='center', va='center', fontsize=14)
                return fig
            
            fig, ax = plt.subplots(figsize=(12, 6))
            category_data = df.groupby('产品类别')[['销售额', '利润']].sum()
            
            x = range(len(category_data))
            width = 0.35
            
            bars1 = ax.bar([i - width/2 for i in x], category_data['销售额'], width, label='销售额', color='#4A90E2', alpha=0.8)
            bars2 = ax.bar([i + width/2 for i in x], category_data['利润'], width, label='利润', color='#50C878', alpha=0.8)
            
            ax.set_xlabel('产品类别', fontsize=12)
            ax.set_ylabel('金额 (元)', fontsize=12)
            ax.set_title('各产品类别销售额与利润对比', fontsize=14, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(category_data.index, fontsize=11)
            ax.legend(fontsize=11)
            ax.grid(axis='y', alpha=0.3)
            
            # 添加数值标签
            def add_labels(bars):
                for bar in bars:
                    height = bar.get_height()
                    ax.annotate(f'{int(height):,}',
                               xy=(bar.get_x() + bar.get_width() / 2, height),
                               xytext=(0, 3),
                               textcoords="offset points",
                               ha='center', va='bottom', fontsize=10)
            
            add_labels(bars1)
            add_labels(bars2)
            
            plt.tight_layout()
            return fig
        except Exception as e:
            print(f"绘制类别对比图失败: {str(e)}")
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(0.5, 0.5, f'绘图失败: {str(e)}', 
                       ha='center', va='center', fontsize=12)
            return fig
    
    def plot_correlation_heatmap(self, correlation: pd.DataFrame) -> plt.Figure:
        """绘制相关性热力图"""
        try:
            # 检查DataFrame是否为空
            if correlation.empty:
                fig, ax = plt.subplots(figsize=(10, 8))
                ax.text(0.5, 0.5, '数据不足，无法绘制图表', 
                       ha='center', va='center', fontsize=14)
                return fig
            
            fig, ax = plt.subplots(figsize=(10, 8))
            heatmap = ax.imshow(correlation, cmap='coolwarm', interpolation='nearest')
            
            # 设置刻度
            ax.set_xticks(np.arange(len(correlation.columns)))
            ax.set_yticks(np.arange(len(correlation.columns)))
            ax.set_xticklabels(correlation.columns, rotation=45, ha='right')
            ax.set_yticklabels(correlation.columns)
            
            # 添加数值标签
            for i in range(len(correlation.columns)):
                for j in range(len(correlation.columns)):
                    ax.text(j, i, f'{correlation.iloc[i, j]:.2f}',
                            ha='center', va='center', color='white', fontweight='bold')
            
            ax.set_title('变量相关性热力图', fontsize=14, fontweight='bold')
            plt.colorbar(heatmap)
            
            plt.tight_layout()
            return fig
        except Exception as e:
            print(f"绘制相关性热力图失败: {str(e)}")
            fig, ax = plt.subplots(figsize=(10, 8))
            ax.text(0.5, 0.5, f'绘图失败: {str(e)}', 
                       ha='center', va='center', fontsize=12)
            return fig
    
    def plot_scatter(self, df: pd.DataFrame, x_col: str, y_col: str) -> plt.Figure:
        """绘制散点图"""
        try:
            # 检查DataFrame是否为空
            if df.empty or x_col not in df.columns or y_col not in df.columns:
                fig, ax = plt.subplots(figsize=(12, 6))
                ax.text(0.5, 0.5, '数据不足，无法绘制图表', 
                       ha='center', va='center', fontsize=14)
                return fig
            
            fig, ax = plt.subplots(figsize=(12, 6))
            # 检查是否存在利润率列
            if '利润率' in df.columns:
                scatter = ax.scatter(df[x_col], df[y_col], c=df['利润率'], cmap='viridis', s=100, alpha=0.7)
                plt.colorbar(scatter, label='利润率 (%)')
            else:
                scatter = ax.scatter(df[x_col], df[y_col], c='#4A90E2', s=100, alpha=0.7)
            
            ax.set_xlabel(x_col, fontsize=12)
            ax.set_ylabel(y_col, fontsize=12)
            ax.set_title(f'{y_col} vs {x_col}散点图', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            return fig
        except Exception as e:
            print(f"绘制散点图失败: {str(e)}")
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.text(0.5, 0.5, f'绘图失败: {str(e)}', 
                       ha='center', va='center', fontsize=12)
            return fig
    
    def save_figure(self, fig: plt.Figure, filename: str) -> None:
        """保存图表"""
        try:
            # 验证文件名参数
            if not filename or not isinstance(filename, str):
                raise ValueError("文件名不能为空且必须为字符串类型")
            fig.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"已保存图表: {filename}")
        except Exception as e:
            raise IOError(f"图表保存失败: {str(e)}")