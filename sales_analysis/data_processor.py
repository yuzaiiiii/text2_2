#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理实现类
"""

import pandas as pd
import io
from .data_interface import DataProcessorInterface

class DataProcessor(DataProcessorInterface):
    """数据处理实现"""
    
    def load_data(self, data_source: str) -> pd.DataFrame:
        """加载数据"""
        try:
            # 验证数据源参数
            if not data_source or not isinstance(data_source, str):
                raise ValueError("数据源不能为空且必须为字符串类型")
            
            # 尝试读取CSV数据
            df = pd.read_csv(io.StringIO(data_source))
            
            # 检查加载的数据是否为空
            if df.empty:
                raise ValueError("加载的数据为空")
            
            return df
        except pd.errors.EmptyDataError:
            raise ValueError("CSV数据格式不正确或为空")
        except pd.errors.ParserError:
            raise ValueError("CSV数据解析错误，请检查数据格式")
        except Exception as e:
            raise ValueError(f"数据加载失败: {str(e)}")
    
    def validate_data(self, df: pd.DataFrame) -> list:
        """验证数据"""
        errors = []
        
        # 检查DataFrame是否为空
        if df.empty:
            errors.append("数据框为空")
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
                # 检查是否可以转换为数值
                try:
                    # 创建临时副本用于验证，不修改原始数据
                    temp_series = pd.to_numeric(df[col], errors='coerce')
                    if temp_series.isnull().any():
                        errors.append(f"{col} 包含非数值数据")
                    if (temp_series <= 0).any():
                        errors.append(f"{col} 包含非正值")
                except Exception as e:
                    errors.append(f"{col} 数据类型错误: {str(e)}")
        
        # 检查成本是否大于销售额
        if '成本' in df.columns and '销售额' in df.columns:
            try:
                cost_series = pd.to_numeric(df['成本'], errors='coerce')
                sales_series = pd.to_numeric(df['销售额'], errors='coerce')
                if (cost_series > sales_series).any():
                    errors.append("存在成本大于销售额的记录")
            except Exception:
                pass  # 如果转换失败，跳过此检查
        
        # 检查日期格式
        if '日期' in df.columns:
            try:
                pd.to_datetime(df['日期'], errors='raise')
            except Exception as e:
                errors.append(f"日期格式不正确: {str(e)}")
        
        return errors
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗数据"""
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return df.copy()
            
            # 创建数据副本，避免修改原始数据
            df = df.copy()
            
            # 转换日期格式
            if '日期' in df.columns:
                df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
                # 处理缺失值 - 只删除日期缺失的记录
                df = df.dropna(subset=['日期'])
            
            # 去除重复记录
            df = df.drop_duplicates()
            
            # 重置索引
            df = df.reset_index(drop=True)
            
            return df
        except Exception as e:
            raise ValueError(f"数据清洗失败: {str(e)}")
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """预处理数据"""
        try:
            # 检查DataFrame是否为空
            if df.empty:
                return df.copy()
            
            # 创建数据副本，避免修改原始数据
            df = df.copy()
            
            # 确保数值列为数值类型
            numeric_cols = ['销售额', '销量', '成本']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
            # 计算利润和利润率
            if '销售额' in df.columns and '成本' in df.columns:
                df['利润'] = df['销售额'] - df['成本']
                # 避免除零错误
                df['利润率'] = df.apply(
                    lambda row: (row['利润'] / row['销售额'] * 100 
                    if row['销售额'] > 0 else 0), 
                    axis=1
                )
            
            # 计算单位售价和单位成本，避免除零错误
            if all(col in df.columns for col in ['销售额', '销量']):
                df['单位售价'] = df.apply(
                    lambda row: row['销售额'] / row['销量'] if row['销量'] > 0 else 0, axis=1)
            if all(col in df.columns for col in ['成本', '销量']):
                df['单位成本'] = df.apply(
                    lambda row: row['成本'] / row['销量'] if row['销量'] > 0 else 0, axis=1)
            
            # 计算每日增长率
            if '日期' in df.columns:
                df = df.sort_values('日期')
                # 填充增长率中的NaN值（第一行）
                if '销售额' in df.columns:
                    df['销售额增长率'] = df['销售额'].pct_change().fillna(0) * 100
                if '利润' in df.columns:
                    df['利润增长率'] = df['利润'].pct_change().fillna(0) * 100
            
            # 标记周末
            if '日期' in df.columns:
                df['是否周末'] = df['日期'].dt.dayofweek.isin([5, 6]).astype(int)
            
            # 促销活动转换为数值
            if '促销活动' in df.columns:
                df['促销活动'] = df['促销活动'].map({'无': 0, '促销': 1}).fillna(0)
            
            # 重置索引
            df = df.reset_index(drop=True)
            
            return df
        except Exception as e:
            raise ValueError(f"数据预处理失败: {str(e)}")