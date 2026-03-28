#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理接口定义
"""

from abc import ABC, abstractmethod
import pandas as pd

class DataProcessorInterface(ABC):
    """数据处理接口"""
    
    @abstractmethod
    def load_data(self, data_source: str) -> pd.DataFrame:
        """加载数据"""
        pass
    
    @abstractmethod
    def validate_data(self, df: pd.DataFrame) -> list:
        """验证数据"""
        pass
    
    @abstractmethod
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗数据"""
        pass
    
    @abstractmethod
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """预处理数据"""
        pass