#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析接口定义
"""

from abc import ABC, abstractmethod
import pandas as pd
import numpy as np

class AnalysisInterface(ABC):
    """数据分析接口"""
    
    @abstractmethod
    def basic_statistics(self, df: pd.DataFrame) -> dict:
        """基础统计分析"""
        pass
    
    @abstractmethod
    def category_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """按类别分析"""
        pass
    
    @abstractmethod
    def time_series_analysis(self, df: pd.DataFrame) -> dict:
        """时间序列分析"""
        pass
    
    @abstractmethod
    def correlation_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """相关性分析"""
        pass
    
    @abstractmethod
    def rfm_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """RFM分析"""
        pass
    
    @abstractmethod
    def anomaly_detection(self, df: pd.DataFrame) -> pd.DataFrame:
        """异常检测"""
        pass