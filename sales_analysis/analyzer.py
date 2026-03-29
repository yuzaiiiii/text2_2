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
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        # 检查必要列是否存在
        required_columns = ['销售额', '销量', '成本', '利润', '利润率']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
        stats_dict = {
            '总体统计': df[['销售额', '销量', '成本', '利润', '利润率']].describe().round(2),
            '总销售额': df['销售额'].sum(),
            '总利润': df['利润'].sum(),
            '平均利润率': df['利润率'].mean().round(2)
        }
        return stats_dict
    
    def category_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """按类别分析"""
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        # 检查必要列是否存在
        required_columns = ['产品类别', '销售额', '销量', '成本', '利润', '利润率', '单位售价', '单位成本']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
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
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        # 检查必要列是否存在
        required_columns = ['日期', '销售额', '销量', '利润']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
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
        
        # 处理线性回归可能的异常
        try:
            slope, intercept, r_value, p_value, std_err = stats.linregress(X, y)
        except Exception as e:
            raise ValueError(f"线性回归分析失败: {str(e)}")
        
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
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        numeric_cols = ['销售额', '销量', '成本', '利润', '单位售价', '单位成本']
        if '促销活动' in df.columns:
            numeric_cols.append('促销活动')
        
        # 检查所有数值列是否存在
        for col in numeric_cols:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
        correlation = df[numeric_cols].corr().round(2)
        return correlation
    
    def rfm_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """RFM分析"""
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        # 检查必要列是否存在
        required_columns = ['日期', '产品类别', '销售额']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
        current_date = df['日期'].max() + timedelta(days=1)
        
        # 修复列名重复的bug，使用pd.NamedAgg明确指定列名
        rfm = df.groupby('产品类别').agg(
            R=('日期', lambda x: (current_date - x.max()).days),
            F=('销售额', 'count'),  # 频率：购买次数
            M=('销售额', 'sum')     # 金额：总销售额
        )
        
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
        # 检查输入数据是否为空
        if df is None or df.empty:
            raise ValueError("数据框为空或未初始化")
            
        numeric_cols = ['销售额', '销量', '利润']
        # 检查所有数值列是否存在
        for col in numeric_cols:
            if col not in df.columns:
                raise ValueError(f"数据框缺少必要列: {col}")
        
        # 计算Z分数，处理可能的全零或常数列
        try:
            z_scores = np.abs(stats.zscore(df[numeric_cols]))
        except Exception as e:
            raise ValueError(f"Z分数计算失败: {str(e)}")
            
        threshold = 3
        outliers = (z_scores > threshold).any(axis=1)
        
        return df[outliers]