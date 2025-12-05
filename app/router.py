"""MCP 路由与工具注册模块

负责将业务能力以 MCP 工具形式注册到 FastMCP 服务实例。
"""
from typing import Any, Literal

from mcp.server import FastMCP

from app.client.tdx.client import TdxClient


def init_tool(app: FastMCP):
    """注册 MCP 工具

    Args:
        app: FastMCP 服务实例

    Returns:
        FastMCP: 注册完成的服务实例
    """
    @app.tool()
    async def get_stock_daily_data(stock_code: str, start_date: str, end_date: str, period="D") -> str:
        """获取股票日线数据

        Args:
            stock_code: 股票代码，例如 `600000`
            start_date: 起始日期，格式 `YYYY-MM-DD`
            end_date: 结束日期，格式 `YYYY-MM-DD`
            period: 周期，支持 `D`/`W`/`M`

        """
        res = TdxClient().get_stock_daily_data(stock_code, start_date, end_date, period)
        return res.to_markdown()

    @app.tool()
    async def get_stock_realtime_data(
        stock_code: str,
    ) -> dict[str, Any]:
        """获取股票实时行情数据

        Args:
            stock_code: 股票代码，例如 `600000`

        """
        res = TdxClient().get_stock_realtime_data(stock_code)
        return res

    @app.tool()
    async def get_stock_k_data(
        stock_code: str,
        category: Literal[0,1,2,3,4,5,6,7,8,9,10,11],
    ) -> dict[str, Any]:
        """
        获取股票 K 线数据
        :param stock_code: 股票代码
        :param category: K线种类
            0 5分钟K线
            1 15分钟K线
            2 30分钟K线
            3 1小时K线
            4 日K线
            5 周K线
            6 月K线
            7 1分钟
            8 1分钟K线 9 日K线
            10 季K线
            11 年K线
        :return:
        """
        res = TdxClient().get_stock_k_data(
            category,
            stock_code,
        )
        return {
            "items": res
        }


    return app
