#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析实现类
"""

import pandas as pd
import numpy as np
from scipy import stats
from datetime import timedelta
from .analysis_interface import AnalysisInterface

class Analyzer(AnalysisInterface):
    """数据分析实现"""
    
    def basic_statistics(self, df: pd.DataFrame) -> dict:
        """基础统计分析"""
        stats_dict = {
            '总体统计': df[['销售额', '销量', '成本', '利润', '利润率']].describe().round(2),
            '总销售额': df['销售额'].sum(),
            '总利润': df['利润'].sum(),
            '平均利润率': df['利润率'].mean().round(2)
        }
        return stats_dict
    
    def category_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """按类别分析"""
        category_stats = df.groupby('产品类别').agg({
            '销售额': ['sum', 'mean', 'max', 'min', 'std'],
            '销量': ['sum', 'mean', 'max', 'min', 'std'],
            '利润': ['sum', 'mean', 'max', 'min', 'std'],
            '利润率': ['mean', 'max', 'min'],
            '单位售价': 'mean',
            '单位成本': 'mean'
        }).round(2)
        return category_stats
    
    def time_series_analysis(self, df: pd.DataFrame) -> dict:
        """时间序列分析"""
        # 每周统计
        df['周'] = df['日期'].dt.isocalendar().week
        weekly_stats = df.groupby('周').agg({
            '销售额': 'sum',
            '销量': 'sum',
            '利润': 'sum'
        }).round(2)
        
        # 趋势分析
        daily_sales = df.groupby('日期')['销售额'].sum()
        
        # 预测分析
        df['日期序号'] = (df['日期'] - df['日期'].min()).dt.days
        X = df['日期序号'].values
        y = df['销售额'].values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(X, y)
        
        return {
            'weekly_stats': weekly_stats,
            'daily_sales': daily_sales,
            'trend': {
                'slope': slope,
                'intercept': intercept,
                'r_value': r_value,
                'p_value': p_value
            }
        }
    
    def correlation_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """相关性分析"""
        numeric_cols = ['销售额', '销量', '成本', '利润', '单位售价', '单位成本']
        if '促销活动' in df.columns:
            numeric_cols.append('促销活动')
        
        correlation = df[numeric_cols].corr().round(2)
        return correlation
    
    def rfm_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        RFM客户价值分析（按产品类别）
        
        R(Recency): 最近一次销售距今天数

        F(Frequency): 销售频次

        M(Monetary): 销售金额

        评分: 四等分评分(1-4)，最终生成RFM组合评分
        """
        current_date = df['日期'].max() + timedelta(days=1)
        
        # 使用多层索引正确计算RFM三个指标
        rfm = df.groupby('产品类别').agg({
            '日期': lambda x: (current_date - x.max()).days,
            '销售额': ['count', 'sum']
        })
        # 重命名列
        rfm.columns = ['R', 'F', 'M']
        
        # RFM评分
        try:
            rfm['R_score'] = pd.qcut(rfm['R'], 4, labels=[4, 3, 2, 1])
            rfm['F_score'] = pd.qcut(rfm['F'].rank(method='first'), 4, labels=[1, 2, 3, 4])
            rfm['M_score'] = pd.qcut(rfm['M'], 4, labels=[1, 2, 3, 4])
            
            rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)
        except Exception as e:
            print(f"RFM评分失败: {e}")
        
        return rfm
    
    def anomaly_detection(self, df: pd.DataFrame) -> pd.DataFrame:
        """异常检测"""
        numeric_cols = ['销售额', '销量', '利润']
        z_scores = np.abs(stats.zscore(df[numeric_cols]))
        threshold = 3
        outliers = (z_scores > threshold).any(axis=1)
        
        return df[outliers]