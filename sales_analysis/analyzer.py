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
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return {}
            
            # 检查必要列是否存在
            required_cols = ['销售额', '销量', '成本', '利润', '利润率']
            available_cols = [col for col in required_cols if col in df.columns]
            
            # 确保至少有一些可用的数值列
            if not available_cols:
                print("警告: 没有找到任何统计分析所需的列")
                return {}
            
            stats_dict = {
                '总体统计': df[available_cols].describe().round(2),
            }
            
            # 只有当列存在时才计算相应的统计量
            if '销售额' in df.columns:
                stats_dict['总销售额'] = df['销售额'].sum()
            if '利润' in df.columns:
                stats_dict['总利润'] = df['利润'].sum()
            if '利润率' in df.columns:
                stats_dict['平均利润率'] = df['利润率'].mean().round(2)
            
            return stats_dict
        except Exception as e:
            print(f"基础统计分析失败: {str(e)}")
            return {}
    
    def category_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """按类别分析"""
        try:
            # 检查DataFrame是否为空
            if df.empty or '产品类别' not in df.columns:
                return pd.DataFrame()
            
            # 构建动态聚合字典
            agg_dict = {}
            
            # 根据列的存在性添加聚合规则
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
            
            # 如果没有可聚合的列，返回空DataFrame
            if not agg_dict:
                print("警告: 没有找到任何可用于类别分析的列")
                return pd.DataFrame()
            
            category_stats = df.groupby('产品类别').agg(agg_dict).round(2)
            return category_stats
        except Exception as e:
            print(f"类别分析失败: {str(e)}")
            return pd.DataFrame()
    
    def time_series_analysis(self, df: pd.DataFrame) -> dict:
        """时间序列分析"""
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return {}
            
            # 检查必要列是否存在
            if '日期' not in df.columns:
                print("警告: 时间序列分析需要'日期'列")
                return {}
            
            # 每周统计
            df = df.copy()
            df['周'] = df['日期'].dt.isocalendar().week
            
            # 构建动态聚合字典
            weekly_agg_dict = {}
            if '销售额' in df.columns:
                weekly_agg_dict['销售额'] = 'sum'
            if '销量' in df.columns:
                weekly_agg_dict['销量'] = 'sum'
            if '利润' in df.columns:
                weekly_agg_dict['利润'] = 'sum'
            
            weekly_stats = pd.DataFrame()
            if weekly_agg_dict:
                weekly_stats = df.groupby('周').agg(weekly_agg_dict).round(2)
            
            # 趋势分析
            daily_sales = pd.Series(dtype='float64')
            if '销售额' in df.columns:
                daily_sales = df.groupby('日期')['销售额'].sum()
            
            # 预测分析 - 只有当存在销售额列时才进行
            trend_info = {'slope': 0, 'intercept': 0, 'r_value': 0, 'p_value': 1.0}
            if '销售额' in df.columns:
                df['日期序号'] = (df['日期'] - df['日期'].min()).dt.days
                X = df['日期序号'].values
                y = df['销售额'].values
                
                # 检查数据量是否足够
                if len(X) >= 2 and len(np.unique(X)) >= 2:
                    slope, intercept, r_value, p_value, std_err = stats.linregress(X, y)
                    trend_info = {
                        'slope': slope,
                        'intercept': intercept,
                        'r_value': r_value,
                        'p_value': p_value
                    }
            
            return {
                'weekly_stats': weekly_stats,
                'daily_sales': daily_sales,
                'trend': trend_info
            }
        except Exception as e:
            print(f"时间序列分析失败: {str(e)}")
            return {}
    
    def correlation_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """相关性分析"""
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return pd.DataFrame()
            
            numeric_cols = ['销售额', '销量', '成本', '利润', '单位售价', '单位成本']
            if '促销活动' in df.columns:
                numeric_cols.append('促销活动')
            
            # 只保留存在的列
            available_cols = [col for col in numeric_cols if col in df.columns]
            
            correlation = df[available_cols].corr().round(2)
            return correlation
        except Exception as e:
            print(f"相关性分析失败: {str(e)}")
            return pd.DataFrame()
    
    def rfm_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """RFM分析"""
        try:
            # 检查DataFrame是否为空
            if df.empty or '产品类别' not in df.columns:
                return pd.DataFrame()
            
            # 检查必要列是否存在
            if '日期' not in df.columns or '销售额' not in df.columns:
                print("警告: RFM分析需要'日期'和'销售额'列")
                return pd.DataFrame()
            
            current_date = df['日期'].max() + timedelta(days=1)
            
            # 修复：使用命名聚合，避免键重复问题
            rfm = df.groupby('产品类别').agg(
                R=('日期', lambda x: (current_date - x.max()).days),
                F=('销售额', 'count'),
                M=('销售额', 'sum')
            )
            
            # RFM评分
            try:
                # 检查数据量是否足够
                if len(rfm) >= 4:
                    # 检查是否有足够的唯一值进行分箱
                    if rfm['R'].nunique() >= 2:
                        rfm['R_score'] = pd.qcut(rfm['R'], 4, labels=[4, 3, 2, 1], duplicates='drop')
                    else:
                        rfm['R_score'] = 1
                    
                    if rfm['F'].nunique() >= 2:
                        rfm['F_score'] = pd.qcut(rfm['F'].rank(method='first'), 4, labels=[1, 2, 3, 4], duplicates='drop')
                    else:
                        rfm['F_score'] = 1
                    
                    if rfm['M'].nunique() >= 2:
                        rfm['M_score'] = pd.qcut(rfm['M'], 4, labels=[1, 2, 3, 4], duplicates='drop')
                    else:
                        rfm['M_score'] = 1
                    
                    rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)
                else:
                    # 数据量不足时，使用简单评分
                    rfm['R_score'] = 1
                    rfm['F_score'] = 1
                    rfm['M_score'] = 1
                    rfm['RFM_score'] = '111'
            except Exception as e:
                print(f"RFM评分失败: {e}")
                # 评分失败时使用默认值
                if 'R_score' not in rfm.columns:
                    rfm['R_score'] = 1
                if 'F_score' not in rfm.columns:
                    rfm['F_score'] = 1
                if 'M_score' not in rfm.columns:
                    rfm['M_score'] = 1
                if 'RFM_score' not in rfm.columns:
                    rfm['RFM_score'] = '111'
            
            return rfm.round(2)
        except Exception as e:
            print(f"RFM分析失败: {str(e)}")
            return pd.DataFrame()
    
    def anomaly_detection(self, df: pd.DataFrame) -> pd.DataFrame:
        """异常检测"""
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return pd.DataFrame()
            
            numeric_cols = ['销售额', '销量', '利润']
            # 只保留存在的列
            available_cols = [col for col in numeric_cols if col in df.columns]
            
            if not available_cols:
                print("警告: 没有找到任何可用于异常检测的数值列")
                return pd.DataFrame()
            
            # 检查数据量是否足够
            if len(df) < 2:
                print("警告: 数据量不足，无法进行异常检测")
                return pd.DataFrame()
            
            # 计算Z-score，处理NaN值
            data_for_zscore = df[available_cols].copy()
            # 填充NaN值为列均值
            for col in available_cols:
                if data_for_zscore[col].isnull().any():
                    col_mean = data_for_zscore[col].mean()
                    data_for_zscore[col] = data_for_zscore[col].fillna(col_mean)
            
            # 检查是否有足够的数据变化
            for col in available_cols:
                if data_for_zscore[col].std() == 0:
                    print(f"警告: 列 '{col}' 的标准差为0，无法计算Z-score")
                    return pd.DataFrame()
            
            z_scores = np.abs(stats.zscore(data_for_zscore))
            threshold = 3
            outliers = (z_scores > threshold).any(axis=1)
            
            return df[outliers]
        except Exception as e:
            print(f"异常检测失败: {str(e)}")
            return pd.DataFrame()