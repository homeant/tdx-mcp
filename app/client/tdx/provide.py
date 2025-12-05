import logging
import threading
import time
from threading import Lock

from pytdx.hq import TdxHq_API

logger = logging.getLogger(__name__)


class TdxProvide:
    hq_api = None
    _connected = False

    def __init__(self):
        self.hq_api = TdxHq_API()
        self._connection()  # 要提前连接一次
        self._start_watch()

    def _connection(self):
        working_servers = [
            {"ip": "115.238.56.198", "port": 7709},
            {"ip": "115.238.90.165", "port": 7709},
            {"ip": "180.153.18.170", "port": 7709},
            {"ip": "119.147.212.81", "port": 7709},  # 备用
        ]
        for server in working_servers:
            try:
                result = self.hq_api.connect(server["ip"], server["port"])
                if result:
                    logger.info(f"成功连接到 {server['ip']}:{server['port']}")
                    self.connected = True
                    return
            except Exception as e:
                logger.info(f"连接到 {server['ip']}:{server['port']} 失败: {e}")
        logger.error("❌ 所有通达信服务器连接失败")
        self.connected = False

    def _start_watch(self):
        def _start_watch_thread():
            while not self.connected:
                self._connection()
                time.sleep(1)

        threading.Thread(target=_start_watch_thread).start()


# 全局实例
_tdx_provide = None
_lock = Lock()


def get_tdx_provide() -> TdxProvide:
    """获取通达信数据提供器实例"""
    global _tdx_provide

    if _tdx_provide is not None:
        return _tdx_provide

    with _lock:
        # 双重检查锁定模式
        if _tdx_provide is not None:
            return _tdx_provide

        _tdx_provide = TdxProvide()
        return _tdx_provide
