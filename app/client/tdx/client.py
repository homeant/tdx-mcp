import logging
from typing import Any, Dict

import pandas as pd

from app.client.schemas import ColumnHandler, DataframeConfig
from app.client.tdx.provide import get_tdx_provide
from app.core.singleton import Singleton
from app.utils.date import SIMPLE_FORMAT, date_parse, get_now, now_format
from app.utils.pandas_utils import scale_to_ten_thousands

logger = logging.getLogger(__name__)


class TdxClient(metaclass=Singleton):

    def __init__(self):
        self._provide = get_tdx_provide()
        self.config = {
            "daily": DataframeConfig(
                rename_columns={}, column_handlers=[ColumnHandler(columns=["amount"], handler=scale_to_ten_thousands)]
            ),
            "realtime": DataframeConfig(
                rename_columns={}, column_handlers=[ColumnHandler(columns=["amount"], handler=scale_to_ten_thousands)]
            ),
        }

    def get_stock_daily_data(self, stock_code: str, start_date: str, end_date: str, period="D") -> pd.DataFrame:
        try:
            market = self._get_market_code(stock_code)
            # 转换日期格式
            start_date = date_parse(start_date)
            end_date = date_parse(end_date)
            days_diff = (end_date - start_date).days

            # 根据周期调整数据量
            if period == "D":
                count = min(days_diff + 10, 800)  # 日线最多800条
            elif period == "W":
                count = min(days_diff // 7 + 10, 800)
            elif period == "M":
                count = min(days_diff // 30 + 10, 800)
            else:
                count = 800

            # 获取K线数据
            category_map = {"D": 9, "W": 5, "M": 6}
            category = category_map.get(period, 9)

            data = self._provide.hq_api.get_security_bars(category, market, stock_code, 0, count)

            if not data:
                return pd.DataFrame()

            # 转换为DataFrame
            return self.config["daily"].apply(pd.DataFrame(data))
        except Exception as e:
            logger.error(f"获取股票数据失败: {e}")
            return pd.DataFrame()

    def get_stock_realtime_data(self, stock_code: str) -> dict[str, Any]:
        """获取实时数据"""
        try:
            market = self._get_market_code(stock_code)
            data_list = self._provide.hq_api.get_security_quotes([(market, stock_code)])
            if not data_list:
                return {}
            data = data_list[0]
            return {
                **data,
                "change": round(data["price"] - data["last_close"], 2),
                "pct_chg": round((data["price"] - data["last_close"]) / data["last_close"] * 100, 2),
            }
        except Exception as e:
            logger.error(f"获取实时数据失败: {e}")
            return {}

    @classmethod
    def _get_market_code(cls, stock_code: str) -> int:
        """
        根据股票代码判断市场
        Args:
            stock_code: 股票代码
        Returns:
            int: 市场代码 (0=深圳, 1=上海)
        """
        if stock_code.startswith(("000", "002", "003", "300")):
            return 0  # 深圳
        elif stock_code.startswith(("600", "601", "603", "605", "688")):
            return 1  # 上海
        else:
            return 0  # 默认深圳

    def get_stock_indicator(self, stock_code: str, period: int = 20) -> Dict[str, Any]:
        try:
            end_date = now_format(SIMPLE_FORMAT)
            start_date = get_now().shift(days=-period * 2).format(SIMPLE_FORMAT)
            df = self.get_stock_daily_data(stock_code, start_date, end_date)
            if df.empty:
                return {}
            # 计算技术指标
            # 移动平均线
            indicators = {
                "MA5": df["close"].rolling(5).mean().iloc[-1] if len(df) >= 5 else None,
                "MA10": df["close"].rolling(10).mean().iloc[-1] if len(df) >= 10 else None,
                "MA20": df["close"].rolling(20).mean().iloc[-1] if len(df) >= 20 else None,
            }

            # RSI
            if len(df) >= 14:
                delta = df["close"].diff()
                gain = (delta.where(delta > 0, 0)).rolling(14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                rs = gain / loss
                indicators["RSI"] = (100 - (100 / (1 + rs))).iloc[-1]

            # MACD
            if len(df) >= 26:
                exp1 = df["close"].ewm(span=12).mean()
                exp2 = df["close"].ewm(span=26).mean()
                macd = exp1 - exp2
                signal = macd.ewm(span=9).mean()
                indicators["MACD"] = macd.iloc[-1]
                indicators["MACD_Signal"] = signal.iloc[-1]
                indicators["MACD_Histogram"] = (macd - signal).iloc[-1]

            # 布林带
            if len(df) >= 20:
                sma = df["close"].rolling(20).mean()
                std = df["close"].rolling(20).std()
                indicators["BB_Upper"] = (sma + 2 * std).iloc[-1]
                indicators["BB_Middle"] = sma.iloc[-1]
                indicators["BB_Lower"] = (sma - 2 * std).iloc[-1]

            return indicators
        except Exception as e:
            logger.error(f"获取技术指标失败: {e}")
            return {}

    def get_stock_k_data(self, category, stock_code):
        market = self._get_market_code(stock_code)
        return self._provide.hq_api.get_security_bars(category, market, stock_code, 1, 800)

