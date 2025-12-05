from typing import Any, Callable, Optional

import numpy as np
import pandas as pd
from pydantic import BaseModel


class ColumnHandler(BaseModel):
    """列处理器配置"""

    columns: list[str] = []
    handler: Callable[[pd.DataFrame, str], pd.Series] = None
    default_value: Optional[Any] = None


class ColumnInfo(BaseModel):
    name: str
    rename: Optional[str] = None
    handler: Callable[[pd.DataFrame, str], pd.Series] = None
    default_value: Optional[Any] = None
    description: Optional[str] = None
    dtype: Optional[str] = None


class DataframeConfig(BaseModel):
    """数据处理器配置"""

    rename_columns: dict[str, str] = {}
    default_fill_value: Optional[Any] = None
    column_handlers: list[ColumnHandler] = []

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """应用配置到DataFrame"""
        df = df.copy()
        # 1. 重命名列
        if self.rename_columns:
            df = df.rename(columns=self.rename_columns)
        if df.empty:
            return df
        # 3. 应用列处理器
        if self.column_handlers:
            for handler_config in self.column_handlers:
                if handler_config.columns and handler_config.handler:
                    for column in handler_config.columns:
                        df[column] = handler_config.handler(df, column)
                if handler_config.default_value is not None:
                    for column in handler_config.columns:
                        df[column] = df[column].fillna(handler_config.default_value)
        # 2. 填充默认值
        if self.default_fill_value is not None:
            df = df.fillna(self.default_fill_value)
        df = df.replace(np.nan, None)
        return df
