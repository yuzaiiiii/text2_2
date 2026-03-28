#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据可视化接口定义
"""

from abc import ABC, abstractmethod
import pandas as pd
import matplotlib.pyplot as plt

class VisualizationInterface(ABC):
    """数据可视化接口"""
    
    @abstractmethod
    def plot_sales_trend(self, df: pd.DataFrame) -> plt.Figure:
        """绘制销售趋势图"""
        pass
    
    @abstractmethod
    def plot_category_comparison(self, df: pd.DataFrame) -> plt.Figure:
        """绘制类别对比图"""
        pass
    
    @abstractmethod
    def plot_correlation_heatmap(self, correlation: pd.DataFrame) -> plt.Figure:
        """绘制相关性热力图"""
        pass
    
    @abstractmethod
    def plot_scatter(self, df: pd.DataFrame, x_col: str, y_col: str) -> plt.Figure:
        """绘制散点图"""
        pass
    
    @abstractmethod
    def save_figure(self, fig: plt.Figure, filename: str) -> None:
        """保存图表"""
        pass