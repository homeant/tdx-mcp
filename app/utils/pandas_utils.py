import logging
from typing import Any, Dict, List, Optional, Union

import pandas as pd
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def scale_to_ten_thousands(df: pd.DataFrame, column: str) -> pd.Series:
    """将数值缩放到万为单位（除以10,000）

    Args:
        df: 包含数值数据的DataFrame
        column: 需要缩放的列名

    Returns:
        pd.Series: 缩放后的数据（万为单位）

    Raises:
        Exception: 转换过程中的异常
    """
    try:
        return (df[column] / 10_000).round(2)
    except Exception as e:
        logger.exception(f"Error scaling {column} to ten thousands")
        raise e


def scale_to_millions(df: pd.DataFrame, column: str) -> pd.Series:
    """将数值缩放到百万为单位（除以1,000,000）

    Args:
        df: 包含数值数据的DataFrame
        column: 需要缩放的列名

    Returns:
        pd.Series: 缩放后的数据（百万为单位）
    """
    try:
        return (df[column] / 1_000_000).round(2)
    except Exception as e:
        logger.exception(f"Error scaling {column} to millions")
        raise e


def scale_to_hundred_millions(df: pd.DataFrame, column: str) -> pd.Series:
    """将数值缩放到亿为单位（除以100,000,000）

    Args:
        df: 包含数值数据的DataFrame
        column: 需要缩放的列名

    Returns:
        pd.Series: 缩放后的数据（亿为单位）
    """
    try:
        return (df[column] / 100_000_000).round(2)
    except Exception as e:
        logger.exception(f"Error scaling {column} to hundred millions")
        raise e


def scale_currency(df: pd.DataFrame, column: str, scale_factor: int, decimal_places: int = 2) -> pd.Series:
    """通用的货币数值缩放函数

    Args:
        df: DataFrame
        column: 列名
        scale_factor: 缩放因子（如10000表示万，100000000表示亿）
        decimal_places: 保留小数位数

    Returns:
        pd.Series: 缩放后的数据
    """
    try:
        return (df[column] / scale_factor).round(decimal_places)
    except Exception as e:
        logger.exception(f"Error scaling {column} with factor {scale_factor}")
        raise e


def format_percentage(df: pd.DataFrame, column: str, decimal_places: int = 2) -> pd.Series:
    """格式化百分比数据

    Args:
        df: 包含百分比数据的DataFrame
        column: 需要格式化的列名
        decimal_places: 保留小数位数

    Returns:
        pd.Series: 格式化后的数据
    """
    try:
        return df[column].round(decimal_places)
    except Exception as e:
        logger.exception(f"Error formatting percentage for {column}")
        raise e


def safe_divide(df: pd.DataFrame, numerator_col: str, denominator_col: str, default_value: float = 0.0) -> pd.Series:
    """安全除法，避免除零错误

    Args:
        df: DataFrame
        numerator_col: 分子列名
        denominator_col: 分母列名
        default_value: 除零时的默认值

    Returns:
        pd.Series: 计算结果
    """
    try:
        return df[numerator_col].div(df[denominator_col]).fillna(default_value)
    except Exception as e:
        logger.exception(f"Error in safe division: {numerator_col} / {denominator_col}")
        raise e


def clean_numeric_column(df: pd.DataFrame, column: str, default_value: Union[int, float] = 0) -> pd.Series:
    """清理数值列，处理非数值数据

    Args:
        df: DataFrame
        column: 列名
        default_value: 非数值时的默认值

    Returns:
        pd.Series: 清理后的数值数据
    """
    try:
        return pd.to_numeric(df[column], errors="coerce").fillna(default_value)
    except Exception as e:
        logger.exception(f"Error cleaning numeric column {column}")
        raise e


def to_dataframe(
    data: Union[List[BaseModel], List[Dict[str, Any]]],
    column_mapping: Optional[Dict[str, str]] = None,
    exclude_fields: Optional[List[str]] = None,
) -> pd.DataFrame:
    """将 Pydantic 对象列表或字典列表转换为 pandas DataFrame

    Args:
        data: Pydantic 对象列表或字典列表
        column_mapping: 列名映射字典，格式为 {原字段名: 新列名}
        exclude_fields: 需要排除的字段列表

    Returns:
        pd.DataFrame: 转换后的 DataFrame

    """
    try:
        if not data:
            return pd.DataFrame()

        # 转换为字典列表
        dict_data = []
        for item in data:
            if isinstance(item, dict):
                # 如果已经是字典，直接使用
                item_dict = item
            elif hasattr(item, "model_dump"):
                # Pydantic v2
                item_dict = item.model_dump()
            elif hasattr(item, "dict"):
                # Pydantic v1
                item_dict = item.dict()
            else:
                # 尝试转换为字典
                item_dict = dict(item) if hasattr(item, "__iter__") else item

            # 排除指定字段
            if exclude_fields:
                item_dict = {k: v for k, v in item_dict.items() if k not in exclude_fields}

            dict_data.append(item_dict)

        # 创建 DataFrame
        df = pd.DataFrame(dict_data)

        # 应用列名映射
        if column_mapping:
            df = df.rename(columns=column_mapping)

        return df

    except Exception as e:
        logger.exception(f"Error converting data to dataframe: {str(e)}")
        raise e
