"""MCP 路由与工具注册模块

负责将业务能力以 MCP 工具形式注册到 FastMCP 服务实例。
"""
from typing import Any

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

    return app
