#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理实现类
"""

import pandas as pd
import numpy as np
import io
from .data_interface import DataProcessorInterface

class DataProcessor(DataProcessorInterface):
    """数据处理实现"""
    
    def load_data(self, data_source: str) -> pd.DataFrame:
        """加载数据"""
        # 检查数据来源是否为空
        if not data_source or not data_source.strip():
            raise ValueError("数据来源不能为空")
            
        try:
            df = pd.read_csv(io.StringIO(data_source))
            return df
        except pd.errors.EmptyDataError:
            raise ValueError("数据内容为空")
        except pd.errors.ParserError:
            raise ValueError("数据格式解析失败，请检查CSV格式是否正确")
        except Exception as e:
            raise ValueError(f"数据加载失败: {str(e)}")
    
    def validate_data(self, df: pd.DataFrame) -> list:
        """验证数据"""
        errors = []
        
        # 检查数据框是否为空
        if df is None or df.empty:
            errors.append("数据框为空或未初始化")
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
                if (df[col] <= 0).any():
                    errors.append(f"{col} 包含非正值")
                # 检查是否存在缺失值
                if df[col].isnull().any():
                    errors.append(f"{col} 包含缺失值")
        
        # 检查成本是否大于销售额
        if '成本' in df.columns and '销售额' in df.columns:
            if (df['成本'] > df['销售额']).any():
                errors.append("存在成本大于销售额的记录")
        
        # 检查日期格式
        if '日期' in df.columns:
            try:
                pd.to_datetime(df['日期'])
            except Exception:
                errors.append("日期格式不正确，无法解析")
        
        return errors
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗数据"""
        # 检查数据框是否为空
        if df is None or df.empty:
            return df
            
        # 转换日期格式
        try:
            df['日期'] = pd.to_datetime(df['日期'])
        except Exception as e:
            raise ValueError(f"日期格式转换失败: {str(e)}")
        
        # 处理缺失值 - 只删除关键列的缺失值，保留其他列的部分数据
        key_columns = ['日期', '产品类别', '销售额', '销量', '成本']
        df = df.dropna(subset=key_columns)
        
        # 去除重复记录
        df = df.drop_duplicates()
        
        return df
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """预处理数据"""
        # 检查数据框是否为空
        if df is None or df.empty:
            return df
            
        # 计算利润和利润率
        df['利润'] = df['销售额'] - df['成本']
        df['利润率'] = (df['利润'] / df['销售额'].replace(0, np.nan)) * 100
        
        # 计算单位售价和单位成本，避免除以零
        df['单位售价'] = df['销售额'] / df['销量'].replace(0, np.nan)
        df['单位成本'] = df['成本'] / df['销量'].replace(0, np.nan)
        
        # 计算每日增长率
        df = df.sort_values('日期')
        df['销售额增长率'] = df['销售额'].pct_change() * 100
        df['利润增长率'] = df['利润'].pct_change() * 100
        
        # 标记周末
        df['是否周末'] = df['日期'].dt.dayofweek.isin([5, 6]).astype(int)
        
        # 促销活动转换为数值
        if '促销活动' in df.columns:
            df['促销活动'] = df['促销活动'].map({'无': 0, '促销': 1}).fillna(0)
        
        return df