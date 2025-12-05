"""MCP 服务入口

基于 FastMCP 初始化服务、注册工具并提供健康检查路由。
"""
import logging

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from app.router import init_tool
from app.settings import settings

logger = logging.getLogger('tdx')

app = FastMCP(
    "tdx MCP",
    debug=True,
    host=settings.HOST,
    port=settings.PORT,
    stateless_http=True,
    log_level="DEBUG",
    mount_path="/"
)

init_tool(app)


@app.custom_route("/_internal/health", methods=["GET"])
async def health_check(request: Request) -> Response:
    """健康检查接口，返回服务状态。"""
    return JSONResponse({"status": "ok"})


def main():
    """启动 MCP 服务。"""
    app.run(transport=settings.TRANSPORT)
    logger.info("start server")


if __name__ == "__main__":
    exit(main())
